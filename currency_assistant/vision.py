"""固定布局的图像补充识别。低置信度不补成默认值。"""
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import urllib.request
import cv2
import numpy as np
from .core import ROOT
from .library import user_dir


def asset_file(kind, item):
    return user_dir() / 'templates' / kind / (hashlib.sha256(item['icon'].encode()).hexdigest()+'.png')


def download_assets(library):
    jobs=[(kind,item) for kind in ('roles','equipment') for item in library[kind].values()]
    def one(job):
        kind,item=job;path=asset_file(kind,item)
        if path.exists():
            return True
        if not item['icon'].startswith('https://'):
            return False
        try:
            with urllib.request.urlopen(item['icon'],timeout=15) as response:
                content=response.read(5_000_000)
            if cv2.imdecode(np.frombuffer(content,np.uint8),cv2.IMREAD_COLOR) is None:
                return False
            path.parent.mkdir(parents=True,exist_ok=True)
            temp=path.with_suffix('.tmp');temp.write_bytes(content);temp.replace(path)
            return True
        except Exception:
            return False
    with ThreadPoolExecutor(max_workers=4) as pool:
        passed=sum(pool.map(one,jobs))
    return {'downloaded':passed,'total':len(jobs)}


class Vision:
    def __init__(self, library):
        self.library=library
        self.details={}
        marker_path=ROOT/'data/markers/new.png'
        self.new_marker=cv2.imread(str(marker_path),cv2.IMREAD_GRAYSCALE) if marker_path.exists() else None
        self.templates={}
        for kind in ('roles','equipment'):
            entries=[]
            for name,item in library[kind].items():
                path=asset_file(kind,item)
                if not path.exists():
                    continue
                raw=cv2.imdecode(np.frombuffer(path.read_bytes(),np.uint8),cv2.IMREAD_GRAYSCALE)
                if raw is not None:
                    entries.append((name,[cv2.resize(raw,(size,size)) for size in ((100,110,120,128,140,150) if kind=='roles' else (32,40,48,56,64))]))
            self.templates[kind]=entries

    def match(self, crop, kind):
        if crop.size==0 or not self.templates[kind]:
            return None
        grey=cv2.cvtColor(crop,cv2.COLOR_RGB2GRAY)
        if kind=='roles':
            h,w=grey.shape;patch=grey[max(0,h//2-30):h//2+30,max(0,w//2-35):w//2+35]
        else:
            patch=cv2.resize(grey,(28,28))
        scores=[]
        for name,variants in self.templates[kind]:
            score=max(float(cv2.matchTemplate(template,patch,cv2.TM_CCOEFF_NORMED).max()) for template in variants if template.shape[0]>=patch.shape[0] and template.shape[1]>=patch.shape[1])
            scores.append((score,name))
        scores.sort(reverse=True)
        threshold=.76 if kind=='roles' else .88
        if scores[0][0]>=threshold and (len(scores)==1 or scores[0][0]-scores[1][0]>=.10):
            return scores[0][1]
        return None

    @staticmethod
    def stars(pixels,x,y,zone):
        # 星标颜色和区域参考 March7thAssistant 的 S2 PC 识别规则（GPL-3.0）。
        top=y+(18 if zone=='前台' else 30)
        patch=pixels[top:y+51,x-34:x+34].astype(np.int16)
        if patch.size==0:
            return None
        r,g,b=patch.transpose(2,0,1)
        mask=((r>223)&(g>171)&(g-b>17))|((b>228)&(g>202)&(b-r>35))
        _,_,stats,centers=cv2.connectedComponentsWithStats(mask.astype(np.uint8))
        good=[c for (_,_,w,h,a),c in zip(stats[1:],centers[1:]) if 21<=a<=140 and 5<=w<=20 and 5<=h<=18]
        return len(good) if 1<=len(good)<=3 and max(c[1] for c in good)-min(c[1] for c in good)<=6 else None

    @staticmethod
    def back_row(pixels):
        candidates=[]
        for n in range(6,10):
            xs=[round(960+(i-(n-1)/2)*142) for i in range(n)]
            scores=[float((np.abs(np.diff(pixels[589:621,x-12:x+12].mean(axis=2),axis=0))>8).mean(axis=1).max()) for x in xs]
            if min(scores)>=.70:
                candidates.append(xs)
        return max(candidates,key=len) if candidates and len({len(xs)%2 for xs in candidates})==1 else []

    def enrich(self, image, state):
        pixels=np.array(image.convert('RGB').resize((1920,1080)))
        state.update(board_complete=False,bench_free=None,inventory=[],image_assets=len(self.templates['roles']))
        if state['page']=='详情' and state.get('detail_name'):
            gear=[];complete=True
            for x in (1646,1731,1819):
                patch=pixels[790:844,x-26:x+26]
                name=self.match(patch,'equipment')
                if name:gear.append(name)
                elif patch.std(axis=(0,1)).max()>8:complete=False
            state['detail_equipment']=gear if complete else None
            if complete:self.details[state['detail_name']]=(time.monotonic(),gear)
            return state
        if state['page'] not in ('棋盘','商店'):
            return state
        # 商店遮挡棋盘时不复用上次身份，避免买卖之后沿用旧阵容。
        if state['page']=='商店':
            for o in state['offers']:
                x=367+269*(o['slot']-1)
                labels=[t['text'] for t in state['tokens'] if x<=t['x']<=x+245 and 40<=t['y']<=280 and t['confidence']>=.9]
                o['is_new']=any(t.strip() in ('未解锁','新图鉴') for t in labels)
                if self.new_marker is not None:
                    area=cv2.cvtColor(pixels[30:340,x:x+245],cv2.COLOR_RGB2GRAY)
                    if area.shape[0]>=self.new_marker.shape[0] and area.shape[1]>=self.new_marker.shape[1]:
                        o['is_new']=o['is_new'] or float(cv2.matchTemplate(area,self.new_marker,cv2.TM_CCOEFF_NORMED).max())>=.95
            return state
        back=self.back_row(pixels)
        centers=[('前台',i,x,405) for i,x in enumerate((745,888,1030,1173))]
        centers += [('后台',i,x,667) for i,x in enumerate(back)]
        centers += [('备战席',i,440+i*125,912) for i in range(9)]
        slots=[]
        text_units=state['units']
        for zone,index,x,y in centers:
            crop=pixels[y-50:y+30,x-50:x+50]
            contrast=float(crop.std(axis=(0,1)).max())
            empty=contrast<10
            name=self.match(crop,'roles') if not empty else None
            nearby=[u for u in text_units if u['zone']==zone and abs(u['x']-x)<60 and abs(u['y']-y)<75]
            if len(nearby)==1:
                name=nearby[0]['name'];empty=False
            slot={'slot_id':f'{zone}:{index}','zone':zone,'index':index,'x':x,'y':y,'empty':empty,'name':name,
                  'stars':self.stars(pixels,x,y,zone) if name else None,'equipment':None,'equipment_complete':False,
                  'fingerprint':hashlib.sha256(cv2.resize(crop,(12,12)).tobytes()).hexdigest()}
            # 卡片下方只接收明确匹配到的图标，不把未识别的区域当成空装备栏。
            gear=[]
            for dx in (-34,0,34):
                item=self.match(pixels[y+51:y+83,x+dx-16:x+dx+16],'equipment')
                if item:
                    gear.append(item)
            if gear:
                slot['equipment']=gear
            slots.append(slot)
        field=[s for s in slots if s['zone']!='备战席' and not s['empty']]
        bench=[s for s in slots if s['zone']=='备战席']
        for slot in slots:
            observed=self.details.get(slot['name'])
            if observed and time.monotonic()-observed[0]<=5 and sum(s['name']==slot['name'] for s in slots)==1:
                slot['equipment']=list(observed[1]);slot['equipment_complete']=True
                slot['equipment_source']='最近5秒内角色详情'
        state['slots']=slots
        state['units']=[s for s in slots if not s['empty']]
        state['bench_free']=sum(s['empty'] for s in bench)
        capacity=state.get('capacity')
        state['board_complete']=bool(back and capacity and len(field)==capacity[0] and all(s['name'] and s['stars'] for s in slots if not s['empty']))
        for x in (1844,1766,1688):
            for y in range(236,657,70):
                name=self.match(pixels[y-24:y+24,x-24:x+24],'equipment')
                if name:
                    state['inventory'].append(name)
        return state


class Tracker:
    def __init__(self):
        self.previous=None
        self.events=[]
        self.board=None
        self.board_time=0

    def update(self,state):
        now=time.monotonic()
        if state.get('stable'):
            current=CounterNames(state.get('units',[]))
            if self.previous is not None and state.get('board_complete'):
                for name,n in (current-self.previous).items():
                    self.events.append(f'观察到新增 {name} ×{n}')
                for name,n in (self.previous-current).items():
                    self.events.append(f'观察到减少 {name} ×{n}（可能出售或合成）')
            if state.get('board_complete'):
                self.previous=current
                self.board={k:state[k] for k in ('units','slots','board_complete','bench_free','capacity')}
                self.board_time=now
                self.board_gold=state.get('gold')
            # 商店打开后至第一次购买之间可引用短时棋盘快照，但任何商店变化立即失效。
            if state['page']=='商店' and self.board and now-self.board_time<=5 and state.get('gold') is not None and state.get('gold')==self.board_gold:
                state.update(self.board)
                state['board_source']='最近5秒内同金币棋盘快照'
        state['events']=self.events[-30:]
        return state


def CounterNames(units):
    from collections import Counter
    return Counter(u['name'] for u in units if u.get('name'))
