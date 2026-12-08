"""从局面输入到客户端渲染的离线验收，不代替 Windows 实机测试。"""
import copy
import json
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from currency_assistant.library import load_library
from currency_assistant.demo import demo_state
from currency_assistant.decision import recommend
lib=load_library();state=demo_state();route='6aeb0be0267945d9413ab4b3'
def run(s,mode='win',version=None,experimental=True):
    return recommend(s,lib,mode,version or lib['version'],experimental,route)
p=run(state)
assert len(p['lineup'])==5
assert sum(x['zone']=='前台' for x in p['lineup'])<=4
assert sum(x['zone']=='后台' for x in p['lineup'])<=6
assert len({x['name'] for x in p['lineup']})==len(p['lineup'])
assert len([a for a in p['actions'] if a['kind']=='buy'])==1
collected=run(state,'collect');assert next(a for a in collected['actions'] if a['kind']=='buy')['slot']==2
poor=copy.deepcopy(state);poor['gold']=0;assert not any(a['kind']=='buy' for a in run(poor)['actions'])
unknown=copy.deepcopy(state);unknown['board_complete']=False
assert not any(a['kind'] in ('buy','sell','deploy') for a in run(unknown)['actions'])
assert not run(state,version='0.0')['actions']
assert not run(state,experimental=False)['actions']
full=copy.deepcopy(state);full['bench_free']=0;assert not any(a['kind']=='buy' for a in run(full)['actions'])
from PySide6.QtWidgets import QApplication
from currency_assistant.ui import Window
app=QApplication([]);w=Window();w.show_demo();w.show();app.processEvents()
assert w.shop.rowCount()==3 and w.target.rowCount()==5
w.mode.setCurrentIndex(1);assert next(a for a in w.plan['actions'] if a['kind']=='buy')['slot']==2
Path('artifacts').mkdir(exist_ok=True);w.grab().save('artifacts/client-preview.png')
w.failure('模拟失去焦点');assert w.state is None and w.shop.rowCount()==0
w.close()
print('通过：合法阵容、互斥购买、收集优先、金币不足、未知局面、版本失配、实验开关、满备战席、客户端切换和状态撤回')
