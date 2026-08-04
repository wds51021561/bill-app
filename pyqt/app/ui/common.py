from datetime import datetime

from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

ALIGN_RIGHT = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
ALIGN_CENTER = Qt.AlignmentFlag.AlignCenter


def format_money(value):
    return f'¥{value:,.2f}'


def format_money0(value):
    return f'¥{value:,.0f}'


def format_datetime(value):
    if not value:
        return ''
    s = str(value).replace('T', ' ')
    if '.' in s:
        s = s.split('.')[0]
    try:
        return datetime.fromisoformat(s).strftime('%Y/%m/%d %H:%M')
    except ValueError:
        return s[:16].replace('-', '/')


def set_prop(widget, name, value):
    widget.setProperty(name, value)
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def add_button(layout, text, slot, primary=False, danger=False):
    b = QPushButton(text)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if primary:
        set_prop(b, 'primary', True)
    if danger:
        set_prop(b, 'danger', True)
    b.clicked.connect(slot)
    layout.addWidget(b)
    return b


def notify(parent, message):
    win = parent.window()
    if hasattr(win, 'statusBar'):
        win.statusBar().showMessage(message, 3000)


def confirm(parent, text, title='确认'):
    return (
        QMessageBox.question(
            parent,
            title,
            text,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        == QMessageBox.StandardButton.Yes
    )


def info(parent, text, title='提示'):
    QMessageBox.information(parent, title, text)


def warn(parent, text, title='提示'):
    QMessageBox.warning(parent, title, text)


def error(parent, text, title='错误'):
    QMessageBox.critical(parent, title, text)


def clear_table(table):
    for r in range(table.rowCount()):
        for c in range(table.columnCount()):
            table.setCellWidget(r, c, None)
    table.setRowCount(0)


def build_table(headers):
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().setVisible(False)
    t.setAlternatingRowColors(True)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.horizontalHeader().setStretchLastSection(True)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    t.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
    t.verticalHeader().setDefaultSectionSize(36)
    t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    return t


def set_item(table, row, col, text, align=None, color=None, bold=False):
    it = QTableWidgetItem(str(text))
    if align is not None:
        it.setTextAlignment(align)
    if color:
        it.setForeground(QColor(color))
    if bold:
        f = it.font()
        f.setBold(True)
        it.setFont(f)
    table.setItem(row, col, it)


def add_buttons(table, row, col, specs):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(4, 2, 4, 2)
    h.setSpacing(4)
    for spec in specs:
        text = spec[0]
        slot = spec[1]
        danger = spec[2] if len(spec) > 2 else False
        enabled = spec[3] if len(spec) > 3 else True
        b = QPushButton(text)
        b.setFixedHeight(24)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setEnabled(enabled)
        if danger:
            set_prop(b, 'danger', True)
        b.clicked.connect(slot)
        h.addWidget(b)
    h.addStretch(1)
    table.setCellWidget(row, col, w)


class ClearableMonthPicker(QWidget):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        self.date_edit = self._make()
        self.date_edit.dateChanged.connect(lambda _: self.changed.emit())
        self.clear_btn = QToolButton()
        self.clear_btn.setText('×')
        self.clear_btn.setToolTip('清除筛选')
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.setFixedSize(22, 22)
        self.clear_btn.clicked.connect(self.clear)
        lay.addWidget(self.date_edit)
        lay.addWidget(self.clear_btn)

    @staticmethod
    def _make():
        from PyQt6.QtWidgets import QDateEdit

        e = QDateEdit()
        e.setCalendarPopup(True)
        e.setDisplayFormat('yyyy-MM')
        e.setMinimumDate(QDate(1900, 1, 1))
        e.setDate(QDate(1900, 1, 1))
        return e

    def clear(self):
        self.date_edit.setDate(QDate(1900, 1, 1))

    def value(self):
        if self.date_edit.date() <= QDate(1900, 1, 1):
            return ''
        return self.date_edit.date().toString('yyyy-MM')


def make_month_edit(date=None):
    from PyQt6.QtWidgets import QDateEdit

    e = QDateEdit()
    e.setCalendarPopup(True)
    e.setDisplayFormat('yyyy-MM')
    e.setMinimumDate(QDate(1900, 1, 1))
    if date:
        e.setDate(date)
    return e


def make_date_edit(date=None):
    from PyQt6.QtWidgets import QDateEdit

    e = QDateEdit()
    e.setCalendarPopup(True)
    e.setDisplayFormat('yyyy-MM-dd')
    if date:
        e.setDate(date)
    return e


def make_buttons_box(buttons=()):
    box = QDialogButtonBox()
    box.setStandardButtons(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
    )
    for b in buttons:
        box.addButton(b)
    box.button(QDialogButtonBox.StandardButton.Ok).setText('确定')
    box.button(QDialogButtonBox.StandardButton.Cancel).setText('取消')
    return box


class PageBase(QWidget):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(0)
        self.title_label = QLabel(title)
        self.title_label.setObjectName('pageTitle')
        header.addWidget(self.title_label)
        header.addStretch(1)
        self.action_buttons = QHBoxLayout()
        self.action_buttons.setSpacing(8)
        header.addLayout(self.action_buttons)
        root.addLayout(header)

        self.filter_widget = QWidget()
        self.filter_layout = QHBoxLayout(self.filter_widget)
        self.filter_layout.setContentsMargins(0, 0, 0, 0)
        self.filter_layout.setSpacing(8)
        root.addWidget(self.filter_widget)
        self.filter_widget.hide()

        self.stats_widget = QWidget()
        self.stats_layout = QHBoxLayout(self.stats_widget)
        self.stats_layout.setContentsMargins(0, 0, 0, 0)
        self.stats_layout.setSpacing(10)
        root.addWidget(self.stats_widget)
        self.stats_widget.hide()

        self.table_host = QWidget()
        self.table_layout = QVBoxLayout(self.table_host)
        self.table_layout.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self.table_host, 1)

    def add_filter(self, widget):
        self.filter_widget.show()
        self.filter_layout.addWidget(widget)

    def add_table(self, table):
        self.table_layout.addWidget(table)

    def set_stats(self, items):
        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        if not items:
            self.stats_widget.hide()
            return
        for label, value in items:
            card = QFrame()
            card.setObjectName('statCard')
            v = QVBoxLayout(card)
            v.setContentsMargins(12, 8, 12, 8)
            v.setSpacing(2)
            l1 = QLabel(label)
            l1.setObjectName('statLabel')
            l2 = QLabel(value)
            l2.setObjectName('statValue')
            v.addWidget(l1)
            v.addWidget(l2)
            self.stats_layout.addWidget(card)
        self.stats_layout.addStretch(1)
        self.stats_widget.show()
