"""版本化策略库。下载候选与启用候选是两个独立操作。"""
import hashlib
import json
import os
import urllib.request
import uuid
from pathlib import Path
from .core import ROOT


def user_dir():
    return Path(os.environ.get('LOCALAPPDATA', Path.home() / '.local/share')) / 'StarRailCurrencyCoach'


def load_library():
    custom = user_dir() / 'library.json'
    return validate(json.loads((custom if custom.exists() else ROOT / 'data/library.json').read_text(encoding='utf-8')))


def validate(pack):
    if not isinstance(pack, dict) or not isinstance(pack.get('roles'), dict) or not isinstance(pack.get('routes'), list) or not isinstance(pack.get('version'), str):
        raise ValueError('策略库结构不完整')
    if not pack['roles'] or not pack['routes']:
        raise ValueError('策略库没有角色或阵容')
    for route in pack['routes']:
        if not route.get('id') or not route.get('stages'):
            raise ValueError('阵容缺少 ID 或阶段')
        for stage in route['stages']:
            for card in stage['cards']:
                if card['name'] not in pack['roles'] or card['zone'] not in ('前台','后台') or not 1 <= card['stars'] <= 4:
                    raise ValueError('阵容包含无法映射的角色、星级或位置')
    return pack


def from_api(config, lineups):
    roles = {r['name']: {'id':r['id'], 'cost':int(r['rarity']), 'icon':r['icon'],
             'position':r['front_back_type'], 'traits':[t['name'] for t in r.get('trait_details',[])]} for r in config['role_list']}
    equipment = {e['name']: {'id':e['id'], 'icon':e['icon'], 'description':e.get('desc',''),
                  'recipes':[[c['name'] for c in recipe.get('childrens',[])] for recipe in e.get('compose_list',[])]} for e in config['equipment_list']}
    routes=[]
    for row in lineups:
        detail=row.get('tourn_detail',{})
        if detail.get('is_expired') or detail.get('rpg_game_big_version') != config['rpg_game_big_version']:
            continue
        stages=[]
        for stage in detail.get('role_stages',[]):
            cards=[]
            for key,zone in [('front_roles','前台'),('back_roles','后台')]:
                for r in stage.get(key,[]):
                    cards.append({'name':r['name'],'zone':zone,'index':r.get('board_index',0),'stars':r['star'],
                                  'equipment':[e['name'] for e in r.get('first_equipments',[])], 'carry':r.get('is_carry',False)})
            stages.append({'phase':stage['stage'],'cards':cards})
        if stages and all(c['name'] in roles for s in stages for c in s['cards']):
            routes.append({'id':row['id'],'title':row['title'],'author':row.get('nickname',''),
                           'description':row.get('description',''), 'verified':False,'stages':stages,
                           'source':'https://act.miyoushe.com/sr/event/currency-wars/index.html#/lineup/'+row['id']})
    pack={'version':config['rpg_game_big_version'],'season':str(config['season_id']), 'roles':roles,'equipment':equipment,'routes':routes}
    pack['digest']=hashlib.sha256(json.dumps(pack,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    return validate(pack)


def sync_library():
    base='https://act-api-takumi.miyoushe.com/event/rpgcurrencywar'
    headers={'Content-Type':'application/json','Origin':'https://act.miyoushe.com','Referer':'https://act.miyoushe.com/',
             'x-rpc-currencywar-tourn':'tourn','x-rpc-device_id':str(uuid.uuid4()),'x-rpc-lang':'zh-cn','x-rpc-platform':'pc'}
    def get(path, body=None):
        req=urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers=headers)
        with urllib.request.urlopen(req,timeout=20) as response:
            payload=json.load(response)
        if payload.get('retcode') != 0:
            raise RuntimeError('数据服务返回错误：'+str(payload.get('retcode')))
        return payload['data']
    config=get('/game/config?game=hkrpg')
    rows=get('/game/lineup/index',{'game':'hkrpg','page':'1','limit':'10','lineup_type':'Tourn','role_ids':[], 'trait_ids':[], 'match_change_job':False,'match_hard':False,'order':'Hot'})['list']
    pack=from_api(config,rows)
    directory=user_dir();directory.mkdir(parents=True,exist_ok=True)
    temp=directory/'library.pending.json'
    temp.write_text(json.dumps(pack,ensure_ascii=False,indent=2),encoding='utf-8')
    temp.replace(directory/'library.json')
    return pack
