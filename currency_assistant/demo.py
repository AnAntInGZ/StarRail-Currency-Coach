"""离线演示使用明确标注的模拟局面，不冒充实机识别。"""

def demo_state():
    names=[('那刻夏','前台',0,2),('刻律德菈','前台',1,1),('白露','后台',0,1),('星期日','备战席',0,1),('花火','备战席',1,1)]
    units=[{'name':n,'zone':z,'index':i,'slot_id':f'{z}:{i}','stars':s,'equipment':[],'equipment_complete':True} for n,z,i,s in names]
    return {'page':'商店','stable':True,'gold':32,'hp':80,'capacity':[3,5],'units':units,'board_complete':True,
            'bench_free':7,'inventory':['火力风暴潮'],'equipment_text':[],'tokens':[],'elapsed':0,
            'offers':[{'slot':1,'name':'知更鸟','price':2,'stars':1,'is_new':False},
                      {'slot':2,'name':'寒鸦','price':4,'stars':1,'is_new':True},
                      {'slot':3,'name':'花火','price':2,'stars':1,'is_new':False}],
            'events':[],'mode':'演示数据','unknown':[]}
