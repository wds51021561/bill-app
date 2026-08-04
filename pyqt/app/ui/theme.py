DARK_QSS = '''
* {
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 13px;
}
QWidget {
    color: #c9cdd4;
    background-color: transparent;
}
QMainWindow, QDialog {
    background-color: #1e1e20;
}
QListWidget#nav {
    background-color: #17171a;
    border: none;
    outline: none;
    padding-top: 6px;
}
QListWidget#nav::item {
    color: #c9cdd4;
    padding: 10px 14px;
    border: none;
}
QListWidget#nav::item:hover {
    background-color: #232326;
    color: #ffffff;
}
QListWidget#nav::item:selected {
    background-color: rgba(22, 93, 255, 0.35);
    color: #ffffff;
    border-left: 3px solid #165dff;
}
QLabel#pageTitle {
    font-size: 20px;
    font-weight: bold;
    color: #f2f3f5;
}
QLabel#statLabel {
    color: #8a8f98;
    font-size: 12px;
}
QLabel#statValue {
    color: #ffffff;
    font-size: 16px;
    font-weight: bold;
}
QFrame#statCard {
    background-color: #2a2b2e;
    border: 1px solid #3d3e42;
    border-radius: 8px;
}
QPushButton {
    background-color: #2a2b2e;
    border: 1px solid #3d3e42;
    border-radius: 4px;
    padding: 5px 14px;
    color: #e8e9ec;
}
QPushButton:hover {
    background-color: #333438;
    border-color: #56575c;
}
QPushButton:pressed {
    background-color: #242528;
}
QPushButton[primary="true"] {
    background-color: #165dff;
    border-color: #165dff;
    color: #ffffff;
}
QPushButton[primary="true"]:hover {
    background-color: #4080ff;
}
QPushButton[danger="true"] {
    color: #f53f3f;
}
QPushButton[danger="true"]:hover {
    background-color: rgba(245, 63, 63, 0.15);
    border-color: #f53f3f;
}
QPushButton:disabled {
    color: #5f6165;
    background-color: #232426;
    border-color: #2e2f33;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit {
    background-color: #26272a;
    border: 1px solid #3d3e42;
    border-radius: 4px;
    padding: 4px 8px;
    selection-background-color: #165dff;
    selection-color: #ffffff;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QTextEdit:focus {
    border-color: #165dff;
}
QComboBox::drop-down {
    border: none;
    width: 22px;
}
QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #c9cdd4;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background-color: #26272a;
    border: 1px solid #3d3e42;
    selection-background-color: #165dff;
    selection-color: #ffffff;
    outline: none;
}
QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {
    width: 16px;
    background-color: #2a2b2e;
    border: none;
}
QCalendarWidget QWidget {
    background-color: #26272a;
    color: #c9cdd4;
}
QCalendarWidget QToolButton {
    background-color: #2a2b2e;
    border: none;
    padding: 4px;
}
QCalendarWidget QAbstractItemView:enabled {
    background-color: #26272a;
    selection-background-color: #165dff;
    selection-color: #ffffff;
}
QTableWidget {
    background-color: #232326;
    border: 1px solid #343539;
    border-radius: 4px;
    gridline-color: #2e2f33;
    alternate-background-color: #1e1f21;
}
QTableWidget::item {
    padding: 2px 6px;
}
QTableWidget::item:selected {
    background-color: rgba(22, 93, 255, 0.4);
    color: #ffffff;
}
QHeaderView::section {
    background-color: #2a2b2e;
    color: #b6bac0;
    border: none;
    border-bottom: 1px solid #3d3e42;
    border-right: 1px solid #343539;
    padding: 6px 8px;
    font-weight: bold;
}
QTableCornerButton::section {
    background-color: #2a2b2e;
    border: none;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #4a4b50;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #5c5d63;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background: transparent;
    height: 10px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #4a4b50;
    border-radius: 4px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background: #5c5d63;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}
QStatusBar {
    background-color: #1e1e20;
    color: #8a8f98;
}
QStatusBar::item {
    border: none;
}
QMessageBox {
    background-color: #232326;
}
QToolTip {
    background-color: #2a2b2e;
    color: #f2f3f5;
    border: 1px solid #3d3e42;
    padding: 4px;
}
'''
