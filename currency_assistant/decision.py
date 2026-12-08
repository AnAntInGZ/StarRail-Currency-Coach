"""以可观察状态和阶段阵容为约束排序；分数不是胜率。"""
from collections import Counter


def recommend(state, library, mode='win', version=None, experimental=False, route_id=None):
    result={'actions':[], 'alternatives':[], 'lineup':[], 'bonds':{}, 'blocked':[], 'route':None}
    if version != library['version']:
        result['blocked'].append('游戏版本未确认或策略版本不匹配')
    if not state.get('stable') or state.get('page') not in ('棋盘','商店'):
        result['blocked'].append('等待稳定的棋盘或商店画面')
    routes=[r for r in library['routes'] if (r['verified'] or experimental) and (not route_id or r['id']==route_id)]
    if not routes:
        result['blocked'].append('没有已验证策略；可在设置中显式开启实验策略')
    if result['blocked']:
        return result
    units=state.get('units',[])
    known=[u for u in units if u.get('name') in library['roles']]
    capacity=state.get('capacity')
    limit=capacity[1] if capacity else None
    phase='Early' if not limit or limit<=5 else 'Middle' if limit<=7 else 'Final'
    def stage_for(route):
        return next((s for s in route['stages'] if s['phase']==phase),route['stages'][-1])
    def route_score(route):
        targets={c['name'] for c in stage_for(route)['cards']}
        owned=sum(12+4*(u.get('stars') or 1) for u in known if u['name'] in targets)
        visible=sum(3 for o in state.get('offers',[]) if o.get('name') in targets)
        return owned+visible
    ranked=sorted(routes,key=route_score,reverse=True)
    route=ranked[0];stage=stage_for(route)
    result['route']={'id':route['id'],'title':route['title'],'phase':phase,'verified':route['verified'],'score':route_score(route)}
    result['alternatives']=[{'title':r['title'],'score':route_score(r),'reason':'比较持有角色、星级与商店匹配程度'} for r in ranked[1:3]]
    targets={c['name']:c for c in stage['cards']}
    all_targets={c['name'] for s in route['stages'] for c in s['cards']}
    complete=state.get('board_complete',False) and all(u.get('stars') for u in known)
    def action(kind,title,reason,priority,**extra):
        result['actions'].append({'kind':kind,'title':title,'reason':reason,'priority':priority,**extra})
    if not complete:
        result['blocked'].append('持有阵容或星级未完整确认，暂停买卖与换人；保留路线目标')
        result['target']=[{'name':c['name'],'zone':c['zone'],'stars':c['stars']} for c in stage['cards']]
    if complete and limit:
        # 同名只选星级最高的一张，避免重复上场虚增羁绊。
        unique={}
        for u in known:
            if u['name'] not in unique or u['stars'] > unique[u['name']]['stars']:
                unique[u['name']]=u
        def score(u):
            target=targets.get(u['name'])
            return 10*u['stars']+library['roles'][u['name']]['cost']*2+(35 if target else 0)+(15 if target and target['carry'] else 0)
        pool=list(unique.values())
        count=min(limit,len(pool),10)
        # 状态只记录前后台人数，每个角色至多处理一次，避免组合枚举随备战席指数增长。
        choices={(0,0):(0,[])}
        for u in pool:
            next_choices=dict(choices)
            position=library['roles'][u['name']]['position']
            zones=[]
            if position!='Back' or targets.get(u['name'],{}).get('zone')=='前台':zones.append('前台')
            if position!='Front':zones.append('后台')
            for (f,b),(value,placed) in choices.items():
                for zone in zones:
                    nf,nb=f+(zone=='前台'),b+(zone=='后台')
                    if nf>4 or nb>6 or nf+nb>count:continue
                    candidate=value+score(u)-(u.get('zone')!=zone)+(6 if targets.get(u['name'],{}).get('zone')==zone else 0)
                    key=(nf,nb)
                    if key not in next_choices or candidate>next_choices[key][0]:
                        next_choices[key]=(candidate,placed+[(u,zone)])
            choices=next_choices
        valid=[(f+b,value,placed) for (f,b),(value,placed) in choices.items() if f>=1]
        best=None
        if valid:
            _,value,placed=max(valid,key=lambda item:(item[0],item[1]))
            best=(value,[u for u,zone in placed],[u for u,zone in placed if zone=='前台'])
        if best:
            _,team,front=best
            for zone,group in [('前台',front),('后台',[u for u in team if u not in front])]:
                group=sorted(group,key=lambda u:targets.get(u['name'],{}).get('index',99))
                for index,u in enumerate(group):
                    result['lineup'].append({'name':u['name'],'stars':u['stars'],'zone':zone,'index':index})
            names={u['name'] for u in team}
            selected_bonds=Counter(t for name in names for t in library['roles'][name]['traits'])
            result['bonds']=dict(selected_bonds)
            if any(u.get('zone')=='备战席' for u in team):
                action('deploy','按推荐阵容补齐上场角色','优先阶段目标和星级，满足前台最多4人、后台最多6人；具体名单见棋盘。',85)
            if any(u['name'] not in names and u.get('zone')!='备战席' for u in known):
                action('bench','将未入选的场上角色移至备战席','保留角色，不将换人自动解释成出售。',80)
            if any(next((p for p in result['lineup'] if p['name']==u['name']),{}).get('zone',u.get('zone'))!=u.get('zone') for u in team):
                action('position','调整前后台位置','推荐站位采用当前阶段攻略，具体格位见推荐棋盘。',75)
        else:
            result['blocked'].append('无法在当前可识别角色中组成合法前后台阵容')
    if complete:
        gold=state.get('gold')
        owned=Counter(u['name'] for u in known)
        for offer in state.get('offers',[]):
            name=offer.get('name');price=offer.get('price')
            if not name or price is None or gold is None or price>gold:
                continue
            collected=mode=='collect' and offer.get('is_new') is True
            if name not in all_targets and not collected:
                continue
            required=targets.get(name,{}).get('stars',2)
            if any(u['name']==name and u['stars']>=required for u in known) and not collected:
                continue
            if state.get('bench_free',0)<=0:
                result['blocked'].append('备战席无已确认空位，暂不建议购买')
                continue
            rank=100 if collected else 90 if name in targets and not owned[name] else 70
            action('buy',f"购买第 {offer['slot']} 格「{name}」",'明确的新图鉴标记优先' if collected else f"{'补充当前阶段目标' if name in targets else '为后续阶段储备'}；花费{price}，购买后剩余{gold-price}。",rank,cost=price,slot=offer['slot'])
        # 只提示一笔购买，备选之间互斥，不把同一笔金币花两次。
        buys=sorted([a for a in result['actions'] if a['kind']=='buy'],key=lambda a:a['priority'],reverse=True)
        result['actions']=[a for a in result['actions'] if a['kind']!='buy']+buys[:1]
        result['purchase_alternatives']=buys[1:3]
        if state.get('bench_free')==0:
            sale=[u for u in known if u.get('zone')=='备战席' and u['name'] not in all_targets and u['stars']==1 and u.get('equipment')==[] and u.get('equipment_complete',False)]
            if sale:
                u=min(sale,key=lambda x:library['roles'][x['name']]['cost'])
                action('sell',f"可出售备战席「{u['name']}」腾位",'该角色一星、装备为空，且不在当前路线任何阶段目标内；仅在决定坚持此路线时采用。',45)
        if gold is not None and not buys:
            action('save','暂时保留金币','当前没有满足购买条件的目标卡；缺少完整商店概率和经验信息时，不盲目建议刷新或升级。',10)
    inventory=Counter(state.get('inventory',[]))
    for u in known:
        if u['name'] not in targets or u.get('equipment') is None or not u.get('equipment_complete',False):
            continue
        for gear in targets[u['name']]['equipment']:
            if gear in u['equipment'] or len(u['equipment'])>=3:
                continue
            if inventory[gear]:
                action('equip',f"给「{u['name']}」装备「{gear}」",'当前阶段攻略推荐，物品栏已识别且角色有装备空位。',65)
                inventory[gear]-=1
                break
            for recipe in library['equipment'].get(gear,{}).get('recipes',[]):
                needed=Counter(recipe)
                if needed and not needed-inventory:
                    action('craft',f"合成「{gear}」供「{u['name']}」使用",'所需材料：'+'、'.join(recipe),60)
                    inventory.subtract(needed)
                    break
            else:
                continue
            break
    result['actions'].sort(key=lambda a:a['priority'],reverse=True)
    result['blocked']=list(dict.fromkeys(result['blocked']))
    return result
