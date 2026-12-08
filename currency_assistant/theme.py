"""客户端和悬浮窗共用样式，避免两处显示产生差异。"""

STYLE = '''
QWidget { background: #10151e; color: #dbe3ef; font-family: "Microsoft YaHei", "PingFang SC", sans-serif; font-size: 13px; }
QLabel { background: transparent; }
QLabel#muted { color: #8998ae; }
QLabel#badge { color: #d9bb83; background: #2b2830; border-radius: 5px; padding: 4px 8px; font-size: 10px; font-weight: 600; }
QLabel#sectionTitle { color: #eef2f9; font-size: 15px; font-weight: 600; }
QLabel#status { color: #9aabc2; padding: 10px 14px; background: #18212d; border-radius: 8px; }
QFrame#card { background: #19212d; border: 1px solid #283242; border-radius: 12px; }
QPushButton, QComboBox { background: #202b3a; border: 1px solid #344155; border-radius: 7px; padding: 9px 14px; min-height: 18px; }
QPushButton:hover, QComboBox:hover { background: #2b3a4f; border-color: #64758f; }
QPushButton:pressed { background: #34445a; }
QPushButton:disabled { color: #566277; background: #19212c; border-color: #26303e; }
QPushButton#primary { background: #e7c68d; color: #25232b; border-color: #e7c68d; font-weight: 600; padding-left: 24px; padding-right: 24px; }
QPushButton#primary:hover { background: #f5dba9; }
QPushButton#primary:disabled { background: #524b40; color: #a09887; border-color: #524b40; }
QPushButton#quiet { background: transparent; border-color: #2b3545; }
QComboBox::drop-down { border: 0; width: 24px; }
QComboBox QAbstractItemView { background: #202b3a; selection-background-color: #3b4c65; padding: 6px; }
QCheckBox { spacing: 8px; background: transparent; padding: 6px; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #65738a; border-radius: 4px; background: #202b3a; }
QCheckBox::indicator:checked { background: #e7c68d; border-color: #e7c68d; image: none; }
QTabWidget::pane { border: 0; }
QTabBar::tab { background: transparent; color: #91a0b5; padding: 12px 22px; border-bottom: 2px solid #283242; }
QTabBar::tab:selected { color: #e7c68d; border-bottom: 2px solid #e7c68d; }
QTabBar::tab:hover { color: #eef2f9; background: #19212d; }
QTextBrowser, QTableWidget { background: #19212d; alternate-background-color: #1d2735; border: 0; padding: 0; selection-background-color: #35465d; selection-color: #ffffff; }
QTextBrowser { padding: 4px; }
QTableWidget::item { padding: 5px; border: 0; }
QHeaderView { background: #19212d; }
QHeaderView::section { background: #19212d; color: #8998ae; font-size: 12px; padding: 6px 6px; border: 0; border-bottom: 1px solid #303c4e; }
QScrollBar:vertical { background: transparent; width: 7px; margin: 0; }
QScrollBar::handle:vertical { background: #42516a; border-radius: 3px; min-height: 24px; }
QScrollBar:horizontal { background: transparent; height: 7px; }
QScrollBar::handle:horizontal { background: #42516a; border-radius: 3px; min-width: 24px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QSplitter::handle { background: transparent; width: 2px; }
QToolTip { background: #263348; color: #eef2f9; border: 1px solid #42516a; padding: 6px; }
'''

DOCUMENT_STYLE = '''
body { color: #dbe3ef; font-size: 13px; }
h2 { color: #e7c68d; font-size: 18px; margin-top: 4px; margin-bottom: 12px; }
h3 { color: #eef2f9; font-size: 15px; margin-top: 18px; margin-bottom: 6px; }
p { color: #a6b5c9; line-height: 150%; margin-bottom: 12px; }
a { color: #9dbaf2; }
'''
