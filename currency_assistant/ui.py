import html
import json
import sys
import time
from pathlib import Path
from PIL import Image
from PySide6.QtCore import Qt,QThread,Signal,QTimer
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,
    QFileDialog,QTextBrowser,QCheckBox,QComboBox,QTabWidget,QTableWidget,QTableWidgetItem,QHeaderView,QSplitter,QFrame)
from .capture import capture_game,enable_dpi,exclude_overlay
from .core import Analyzer,Stability,normalize
from .library import load_library,sync_library,user_dir
from .vision import Vision,Tracker,download_assets
from .decision import recommend
from .demo import demo_state
from .theme import STYLE, DOCUMENT_STYLE


class Reader(QThread):
    result=Signal(dict)
    failed=Signal(str)
    busy=Signal()
    def __init__(self,library,image_path=None):
        super().__init__();self.library=library;self.image_path=image_path
    def run(self):
        try:
            analyzer=Analyzer();analyzer.names={normalize(n):n for n in self.library['roles']}
            analyzer.equipment={normalize(n):n for n in self.library['equipment']}
            stability=Stability();vision=Vision(self.library);tracker=Tracker()
            while not self.isInterruptionRequested():
                self.busy.emit()
                try:
                    if self.image_path:
                        with Image.open(self.image_path) as source: frame=source.convert('RGB')
                    else: frame=capture_game()
                    state=vision.enrich(frame,analyzer.scan(frame));stability.update(state)
                    if self.image_path: state['stable']=True
                    tracker.update(state)
                    state['mode']='截图' if self.image_path else '实时'
                    if not self.isInterruptionRequested(): self.result.emit(state)
                except Exception as error:
                    stability.reset();tracker=Tracker();self.failed.emit(str(error))
                if self.image_path: break
                for _ in range(5):
                    if self.isInterruptionRequested():break
                    self.msleep(100)
        except Exception as error:self.failed.emit(str(error))


class Job(QThread):
    done=Signal(object)
    failed=Signal(str)
    def __init__(self,fn):super().__init__();self.fn=fn
    def run(self):
        try:self.done.emit(self.fn())
        except Exception as error:self.failed.emit(str(error))


class Overlay(QWidget):
    def __init__(self):
        super().__init__();self.setWindowTitle('货币战争 · 随局建议')
        self.setWindowFlags(Qt.WindowType.Tool|Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.resize(380,310);layout=QVBoxLayout(self)
        self.text=QTextBrowser();layout.addWidget(self.text)
        self.text.setHtml('<h3>等待局面</h3>')


def table(headers):
    widget=QTableWidget(0,len(headers));widget.setHorizontalHeaderLabels(headers)
    widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    widget.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    widget.verticalHeader().hide()
    widget.verticalHeader().setDefaultSectionSize(32)
    widget.setShowGrid(False)
    widget.setAlternatingRowColors(True)
    widget.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    return widget


def panel(title, widget):
    frame=QFrame();frame.setObjectName('card')
    layout=QVBoxLayout(frame);layout.setContentsMargins(16,12,16,12);layout.setSpacing(8)
    label=QLabel(title);label.setObjectName('sectionTitle')
    layout.addWidget(label);layout.addWidget(widget)
    return frame


def fill(widget,rows):
    widget.setRowCount(len(rows))
    for i,row in enumerate(rows):
        for j,value in enumerate(row):widget.setItem(i,j,QTableWidgetItem(str(value) if value is not None else '未知'))


class Window(QMainWindow):
    def __init__(self):
        super().__init__();self.library=load_library();self.worker=None;self.job=None;self.state=None;self.plan=None
        self.last_result=0;self.session=[]
        self.setWindowTitle('StarRail Currency Coach · 货币战争助手');self.resize(1280,900);self.setMinimumSize(1060,760)
        self.overlay=Overlay()
        root=QWidget();self.setCentralWidget(root);layout=QVBoxLayout(root);layout.setContentsMargins(28,24,28,20);layout.setSpacing(18)
        header=QHBoxLayout();title=QLabel('货币战争助手');title.setStyleSheet('font-size:26px;font-weight:700;color:#f1f5fa')
        header.addWidget(title);badge=QLabel('ALPHA');badge.setObjectName('badge');header.addWidget(badge);header.addStretch();self.mode=QComboBox();self.mode.addItems(['胜率优先','收集优先']);header.addWidget(self.mode)
        self.route=QComboBox();self.route.setMinimumWidth(300);self.route.setMaximumWidth(380);header.addWidget(self.route);layout.addLayout(header)
        controls=QHBoxLayout()
        self.live=QPushButton('开始陪玩');self.file=QPushButton('导入截图');self.demo=QPushButton('离线演示');self.stop=QPushButton('停止');self.stop.setEnabled(False)
        self.floating=QCheckBox('游戏悬浮窗');self.export=QPushButton('导出本局记录')
        for w in (self.live,self.file,self.demo,self.stop,self.floating,self.export):controls.addWidget(w)
        controls.addStretch();layout.addLayout(controls);self.live.setObjectName('primary');self.stop.setObjectName('quiet');self.export.setObjectName('quiet')
        self.status=QLabel('准备就绪 · 选择离线演示，或开始读取游戏');self.status.setWordWrap(True);self.status.setObjectName('status');layout.addWidget(self.status)
        self.tabs=QTabWidget();layout.addWidget(self.tabs)
        overview=QWidget();ov=QVBoxLayout(overview);ov.setContentsMargins(0,18,0,0);ov.setSpacing(18)
        metric_row=QHBoxLayout();metric_row.setSpacing(16);self.metric_values=[]
        for name,color in [('金币','#e9c785'),('生命','#7ed8bf'),('人口','#a9bafb')]:
            frame=QFrame();frame.setObjectName('card');box=QVBoxLayout(frame);box.setContentsMargins(20,14,20,14)
            label=QLabel(name);label.setObjectName('muted');value=QLabel('—');value.setStyleSheet(f'font-size:30px;font-weight:600;color:{color}')
            box.addWidget(label);box.addWidget(value);metric_row.addWidget(frame);self.metric_values.append(value)
        self.metrics=QLabel();self.metrics.hide();ov.addLayout(metric_row)
        split=QSplitter();split.setChildrenCollapsible(False);left=QWidget();ll=QVBoxLayout(left);ll.setContentsMargins(0,0,8,0);ll.setSpacing(16)
        self.shop=table(['格位','角色','价格','图鉴']);ll.addWidget(panel('当前商店',self.shop),2)
        self.board=table(['区域','位置','角色','星级','装备']);ll.addWidget(panel('场上与备战席',self.board),3)
        right=QWidget();rl=QVBoxLayout(right);rl.setContentsMargins(8,0,0,0);rl.setSpacing(16)
        self.advice=QTextBrowser();rl.addWidget(panel('下一步建议',self.advice),1)
        self.target=table(['区域','位置','角色','星级']);rl.addWidget(panel('推荐上场',self.target),1)
        split.addWidget(left);split.addWidget(right);split.setSizes([610,570]);ov.addWidget(split)
        self.tabs.addTab(overview,'实时局面')
        self.routes=QTextBrowser();self.routes.setOpenExternalLinks(True);self.tabs.addTab(self.routes,'阵容库')
        self.history=QTextBrowser();self.tabs.addTab(self.history,'对局记录')
        self.raw=QTextBrowser();self.tabs.addTab(self.raw,'识别详情')
        settings=QWidget();sl=QVBoxLayout(settings)
        self.version=QComboBox();self.version.addItem('游戏版本尚未确认',None);self.version.addItem(self.library['version'],self.library['version'])
        self.experimental=QCheckBox('允许实验策略（规则可计算，未经过实战胜率验证）')
        sl.addWidget(QLabel('当前游戏版本'));sl.addWidget(self.version);sl.addWidget(self.experimental)
        self.sync=QPushButton('同步候选阵容与版本数据');self.assets=QPushButton('下载角色与装备识别素材')
        sl.addWidget(self.sync);sl.addWidget(self.assets)
        self.settings_note=QLabel('Windows 国服简体中文，1920×1080 客户区。\n推理在本地完成；同步数据及首次模型下载需要联网。\n未知状态会暂停依赖该状态的建议，不需要手动录入阵容。')
        self.settings_note.setWordWrap(True);sl.addWidget(self.settings_note);sl.addStretch();self.tabs.addTab(settings,'设置')
        self.setStyleSheet(STYLE)
        self.overlay.setStyleSheet(STYLE)
        for browser in (self.advice,self.routes,self.history,self.raw,self.overlay.text):
            browser.document().setDefaultStyleSheet(DOCUMENT_STYLE)
            browser.setFrameShape(QFrame.Shape.NoFrame)
        self.history.setPlaceholderText('确认局面后，对局记录会显示在这里。')
        self.raw.setPlaceholderText('读取截图或游戏画面后，可在这里查看识别结果。')
        self.live.clicked.connect(lambda:self.start());self.file.clicked.connect(self.open_image);self.stop.clicked.connect(self.stop_reading)
        self.demo.clicked.connect(self.show_demo);self.export.clicked.connect(self.save_session);self.floating.toggled.connect(self.toggle_overlay)
        self.mode.currentIndexChanged.connect(self.render);self.route.currentIndexChanged.connect(self.render)
        self.version.currentIndexChanged.connect(self.render);self.experimental.toggled.connect(self.render)
        self.sync.clicked.connect(lambda:self.run_job(sync_library,self.synced));self.assets.clicked.connect(lambda:self.run_job(lambda:download_assets(self.library),self.assets_done))
        self.timer=QTimer(self);self.timer.timeout.connect(self.expire);self.timer.start(500)
        self.refresh_library();self.restore_settings();self.render()

    def refresh_library(self):
        self.route.clear();self.route.addItem('自动比较阵容',None)
        parts=[]
        for r in self.library['routes']:
            self.route.addItem(r['title'],r['id']);parts.append('<h2>'+html.escape(r['title'])+'</h2><p>'+html.escape(r['description'])+'</p>')
            for s in r['stages']:
                parts.append('<h3>'+{'Early':'前期','Middle':'中期','Final':'成型'}.get(s['phase'],s['phase'])+'</h3>')
                for zone in ('前台','后台'):parts.append('<p>'+zone+'：'+html.escape('、'.join(c['name']+' '+str(c['stars'])+'星' for c in s['cards'] if c['zone']==zone))+'</p>')
            parts.append('<p>作者：'+html.escape(r['author'])+' · <a href="'+html.escape(r['source'],quote=True)+'">原攻略</a> · '+('已验证' if r['verified'] else '实验策略')+'</p>')
        self.routes.setHtml(''.join(parts))

    def restore_settings(self):
        try:
            data=json.loads((user_dir()/'settings.json').read_text(encoding='utf-8'))
            self.mode.setCurrentIndex(data.get('mode',0))
        except (OSError,ValueError):pass
        # 版本和实验策略每次启动重新确认，避免把旧选择当作新版本授权。

    def run_job(self,fn,callback):
        if self.worker and self.worker.isRunning() or self.job and self.job.isRunning():return
        self.sync.setEnabled(False);self.assets.setEnabled(False);self.live.setEnabled(False)
        self.job=Job(fn);self.job.done.connect(callback);self.job.failed.connect(self.failure)
        self.job.finished.connect(self.job_finished);self.job.start();self.status.setText('正在更新数据，请稍候…')

    def job_finished(self):
        self.sync.setEnabled(True);self.assets.setEnabled(True);self.live.setEnabled(True)

    def synced(self,pack):
        self.library=pack;self.state=None;self.session=[];self.experimental.setChecked(False)
        self.version.clear();self.version.addItem('游戏版本尚未确认',None);self.version.addItem(pack['version'],pack['version'])
        self.refresh_library();self.render();self.status.setText(f"已同步 {len(pack['routes'])} 条候选阵容；版本或内容更新后需重新确认策略。")

    def assets_done(self,result):self.status.setText(f"识别素材就绪：{result['downloaded']}/{result['total']}；重新开始陪玩后加载。")

    def toggle_overlay(self,on):
        self.overlay.setVisible(on)
        if on and not exclude_overlay(int(self.overlay.winId())):
            self.status.setText('无法从采集中排除悬浮窗');self.floating.setChecked(False)

    def start(self,path=None):
        if self.worker and self.worker.isRunning() or self.job and self.job.isRunning():return
        if not path and (not exclude_overlay(int(self.winId())) or self.floating.isChecked() and not exclude_overlay(int(self.overlay.winId()))):
            self.failure('窗口排除失败，暂停采集以避免识别助手自身文字');return
        self.state=None;self.session=[];self.render();self.live.setEnabled(False);self.file.setEnabled(False);self.demo.setEnabled(False);self.stop.setEnabled(True)
        self.sync.setEnabled(False);self.assets.setEnabled(False)
        self.worker=Reader(self.library,path);self.worker.result.connect(self.receive);self.worker.failed.connect(self.failure);self.worker.busy.connect(self.on_busy);self.worker.finished.connect(self.finished);self.worker.start()

    def on_busy(self):
        self.status.setText('正在分析画面…')
        if self.state:self.state['stable']=False;self.render()

    def receive(self,state):
        if self.worker and self.worker.isInterruptionRequested():return
        self.state=state;self.last_result=time.monotonic();self.render()
        self.status.setText(f"{state.get('mode','截图')} · {state['page']} · 分析 {state['elapsed']:.2f} 秒 · "+('局面已确认' if state.get('board_complete') else '部分状态待确认'))
        if state.get('stable'):
            self.session.append({'time':time.strftime('%H:%M:%S'),'state':state.copy(),'plan':self.plan});self.session=self.session[-200:]
            self.history.setPlainText('\n\n'.join(x['time']+' '+x['state']['page']+'\n'+'\n'.join(a['title'] for a in x['plan']['actions']) for x in self.session[-30:]))

    def show_demo(self):
        self.worker=None;self.version.setCurrentIndex(1);self.experimental.setChecked(True)
        self.route.setCurrentIndex(max(0,self.route.findData('6aeb0be0267945d9413ab4b3')))
        self.receive(demo_state());self.status.setText('离线演示 · 模拟局面，不是当前游戏状态')

    def render(self):
        if not self.state:
            for value in self.metric_values:value.setText('—')
            self.metrics.setText('金币 —   生命 —   人口 —');fill(self.shop,[]);fill(self.board,[]);fill(self.target,[])
            self.advice.setHtml('<h2>准备开始</h2><p>读取游戏后，在这里查看当前操作、理由和下一步目标。</p>');self.overlay.text.setHtml('<h3>等待新的局面</h3>');return
        s=self.state
        self.plan=recommend(s,self.library,'collect' if self.mode.currentIndex() else 'win',self.version.currentData(),self.experimental.isChecked(),self.route.currentData())
        self.metrics.setText(f"金币 {s.get('gold','—')}　生命 {s.get('hp','—')}　人口 {'/'.join(map(str,s['capacity'])) if s.get('capacity') else '未知'}")
        for label,value in zip(self.metric_values,(s.get('gold'),s.get('hp'),'/'.join(map(str,s['capacity'])) if s.get('capacity') else None)):
            label.setText(str(value) if value is not None else '—')
        fill(self.shop,[(o['slot'],o.get('name'),o.get('price'),'未解锁' if o.get('is_new') else '未确认') for o in s['offers']])
        fill(self.board,[(u['zone'],u.get('index',0)+1,u.get('name'),'★'*u['stars'] if u.get('stars') else '未知','、'.join(u['equipment']) or '—' if u.get('equipment') is not None else '未知') for u in s['units']])
        fill(self.target,[(u['zone'],u.get('index',0)+1,u['name'],'★'*u['stars']) for u in self.plan['lineup'] or self.plan.get('target',[])])
        escape=html.escape;parts=[]
        if self.plan['route']:parts.append('<h2>'+escape(self.plan['route']['title'])+'</h2><p>'+('实验策略 · ' if not self.plan['route']['verified'] else '')+'根据当前阶段比较候选，不代表胜率预测。</p>')
        for a in self.plan['actions']:parts.append('<h3>'+escape(a['title'])+'</h3><p>'+escape(a['reason'])+'</p>')
        for reason in self.plan['blocked']:parts.append('<p style="color:#e9b66f">'+escape(reason)+'</p>')
        if self.plan['bonds']:parts.append('<p>推荐阵容羁绊人数：'+escape('、'.join(f'{k} {v}' for k,v in self.plan['bonds'].items()))+'（不推断触发档位）</p>')
        for alt in self.plan.get('purchase_alternatives',[]):parts.append('<p>互斥备选：'+escape(alt['title'])+'</p>')
        for alt in self.plan['alternatives']:parts.append('<p>备选路线：'+escape(alt['title'])+' · 匹配分 '+str(alt['score'])+'</p>')
        content=''.join(parts) or '<p>当前没有可执行建议</p>'
        self.advice.setHtml(content);self.overlay.text.setHtml(('<p>演示数据</p>' if s.get('mode')=='演示数据' else '')+content)
        self.raw.setPlainText(json.dumps({k:v for k,v in s.items() if k!='slots'},ensure_ascii=False,indent=2))

    def failure(self,message):self.state=None;self.render();self.status.setText(message)
    def finished(self):
        for w in (self.live,self.file,self.demo,self.sync,self.assets):w.setEnabled(True)
        self.stop.setEnabled(False)
    def stop_reading(self):
        if self.worker:self.worker.requestInterruption()
        self.failure('已停止陪玩')
    def expire(self):
        if self.state and self.state.get('mode')=='实时' and time.monotonic()-self.last_result>4:self.failure('旧局面已过期，等待新画面')
    def open_image(self):
        path,_=QFileDialog.getOpenFileName(self,'选择游戏截图','','图片 (*.png *.jpg *.jpeg *.webp)')
        if path:self.start(path)
    def save_session(self):
        if not self.session:return
        path,_=QFileDialog.getSaveFileName(self,'导出对局记录','session.json','JSON (*.json)')
        if path:
            try:Path(path).write_text(json.dumps(self.session,ensure_ascii=False,indent=2),encoding='utf-8')
            except OSError as error:self.status.setText(str(error))
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():
            self.worker.requestInterruption();self.worker.finished.connect(self.close);event.ignore();return
        if self.job and self.job.isRunning():
            self.status.setText('等待当前数据请求完成后关闭');self.job.finished.connect(self.close);event.ignore();return
        try:
            user_dir().mkdir(parents=True,exist_ok=True);(user_dir()/'settings.json').write_text(json.dumps({'mode':self.mode.currentIndex()}),encoding='utf-8')
        except OSError:pass
        self.overlay.close();event.accept()


def launch():
    enable_dpi();app=QApplication(sys.argv);window=Window();window.show();sys.exit(app.exec())
