from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import QHBoxLayout, QListWidget, QListWidgetItem, QMainWindow, QStackedWidget, QWidget

from .pages.account_balance_page import AccountBalancePage
from .pages.account_page import AccountPage
from .pages.asset_page import AssetPage
from .pages.category_page import CategoryPage
from .pages.expense_page import ExpensePage
from .pages.record_archived_page import RecordArchivedPage
from .pages.record_list_page import RecordListPage
from .pages.record_workflow_config_page import WorkflowConfigPage

NAV_GROUPS = [
    (
        '记账',
        [
            ('💰 消费记录', ExpensePage),
            ('💳 账户管理', AccountPage),
            ('🏦 账户余额', AccountBalancePage),
            ('🏷️ 消费类别', CategoryPage),
            ('📱 数码资产', AssetPage),
        ],
    ),
    (
        '记录',
        [
            ('📋 流程记录', RecordListPage),
            ('📦 归档记录', RecordArchivedPage),
            ('⚙️ 流程配置', WorkflowConfigPage),
        ],
    ),
]


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Bill App 记账管理')
        self.resize(1440, 900)
        self.setFont(QFont('Microsoft YaHei', 10))

        central = QWidget()
        lay = QHBoxLayout(central)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.nav = QListWidget()
        self.nav.setObjectName('nav')
        self.nav.setFixedWidth(190)
        self.nav.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.pages = QStackedWidget()

        for group_title, items in NAV_GROUPS:
            g_item = QListWidgetItem(group_title)
            g_item.setFlags(Qt.ItemFlag.NoItemFlags)
            g_item.setForeground(QColor('#8a8f98'))
            f = g_item.font()
            f.setBold(True)
            f.setPointSize(10)
            g_item.setFont(f)
            g_item.setData(Qt.ItemDataRole.UserRole, None)
            self.nav.addItem(g_item)
            for label, page_cls in items:
                page = page_cls(parent=self)
                page_index = self.pages.addWidget(page)
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, page_index)
                self.nav.addItem(item)

        lay.addWidget(self.nav)
        lay.addWidget(self.pages, 1)
        self.setCentralWidget(central)
        self.statusBar().showMessage('就绪')

        self.nav.itemClicked.connect(self.on_nav_clicked)
        self.nav.setCurrentRow(1)
        self.pages.setCurrentIndex(0)

    def on_nav_clicked(self, item):
        index = item.data(Qt.ItemDataRole.UserRole)
        if index is not None and 0 <= index < self.pages.count():
            self.pages.setCurrentIndex(index)
