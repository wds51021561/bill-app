from PyQt6.QtWidgets import QDialog, QFormLayout, QLineEdit

from ... import repository
from ..common import (
    ALIGN_RIGHT,
    PageBase,
    add_button,
    add_buttons,
    build_table,
    clear_table,
    confirm,
    error,
    make_buttons_box,
    notify,
    set_item,
    warn,
)


class AccountPage(PageBase):
    def __init__(self, parent=None):
        super().__init__('💳 账户管理', parent)
        add_button(self.action_buttons, '新增账户', self.open_add, primary=True)
        add_button(self.action_buttons, '清空数据', self.clear_all, danger=True)

        self.table = build_table(['ID', '账户名称', '排序', '操作'])
        self.add_table(self.table)
        self.load()

    def load(self):
        accounts = repository.account_find_all()
        t = self.table
        clear_table(t)
        for row, a in enumerate(accounts):
            t.insertRow(row)
            set_item(t, row, 0, a['id'], align=ALIGN_RIGHT)
            set_item(t, row, 1, a['name'])
            set_item(t, row, 2, a['sort_order'], align=ALIGN_RIGHT)
            add_buttons(
                t,
                row,
                3,
                [('删除', lambda _=False, a=a: self.delete_account(a), True)],
            )

    def open_add(self):
        dlg = QDialog(self)
        dlg.setWindowTitle('新增账户')
        dlg.setMinimumWidth(360)
        form = QFormLayout(dlg)
        form.setSpacing(12)
        name_edit = QLineEdit()
        name_edit.setPlaceholderText('如：支付宝、微信、工行')
        form.addRow('账户名称', name_edit)
        box = make_buttons_box()
        box.accepted.connect(dlg.accept)
        box.rejected.connect(dlg.reject)
        form.addRow(box)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        name = name_edit.text().strip()
        if not name:
            warn(self, '账户名称不能为空')
            return
        try:
            repository.account_create(name, len(repository.account_find_all()))
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '创建成功')
        self.load()

    def delete_account(self, account):
        if not confirm(self, '确认删除该账户?'):
            return
        try:
            repository.account_delete(account['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()

    def clear_all(self):
        if not confirm(self, '确认清空所有记账数据？（消费记录、余额、账户、类别、资产）'):
            return
        try:
            repository.data_clear_all()
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '已清空所有数据')
        self.load()
