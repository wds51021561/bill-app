from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QDialog, QDoubleSpinBox, QFormLayout, QLabel

from ... import repository
from ..common import (
    ALIGN_RIGHT,
    ClearableMonthPicker,
    PageBase,
    add_button,
    add_buttons,
    build_table,
    clear_table,
    confirm,
    error,
    make_buttons_box,
    make_month_edit,
    notify,
    set_item,
    warn,
    format_money,
)


class BalanceFormDialog(QDialog):
    def __init__(self, account_names, data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle('编辑月度余额' if data else '新增月度余额')
        self.setMinimumWidth(420)
        form = QFormLayout(self)
        form.setSpacing(12)
        self.month_edit = make_month_edit()
        self.spins = {}
        form.addRow('月份', self.month_edit)
        for name in account_names:
            sp = QDoubleSpinBox()
            sp.setRange(-999999999.0, 999999999.0)
            sp.setDecimals(2)
            self.spins[name] = sp
            form.addRow(name, sp)
        box = make_buttons_box()
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        form.addRow(box)
        if data:
            d = QDate.fromString(data['date'][:7], 'yyyy-MM')
            if d.isValid():
                self.month_edit.setDate(d)
            for acc in data['accounts']:
                if acc['name'] in self.spins:
                    self.spins[acc['name']].setValue(float(acc['amount'] or 0))

    def values(self):
        return {
            'date': self.month_edit.date().toString('yyyy-MM') + '-01',
            'accounts': [
                {'name': n, 'amount': sp.value()} for n, sp in self.spins.items()
            ],
        }


class AccountBalancePage(PageBase):
    def __init__(self, parent=None):
        super().__init__('🏦 账户余额', parent)
        add_button(self.action_buttons, '新增月份', self.open_add, primary=True)

        self.start_filter = ClearableMonthPicker()
        self.end_filter = ClearableMonthPicker()
        self.start_filter.changed.connect(self.render)
        self.end_filter.changed.connect(self.render)

        self.add_filter(QLabel('起始月份'))
        self.add_filter(self.start_filter)
        self.add_filter(QLabel('结束月份'))
        self.add_filter(self.end_filter)

        self.table = build_table([])
        self.add_table(self.table)
        self.account_names = []
        self.month_data = []
        self.load()

    def load(self):
        self.month_data = repository.balance_find_all()
        self.account_names = repository.balance_find_accounts()
        self.render()

    def render(self):
        start = self.start_filter.value()
        end = self.end_filter.value()
        filtered = [
            m
            for m in self.month_data
            if (not start or m['date'][:7] >= start) and (not end or m['date'][:7] <= end)
        ]
        headers = ['日期', '合计'] + list(self.account_names) + ['操作']
        t = self.table
        t.clear()
        t.setColumnCount(len(headers))
        t.setHorizontalHeaderLabels(headers)
        clear_table(t)
        for row, m in enumerate(filtered):
            t.insertRow(row)
            set_item(t, row, 0, m['date'])
            total = sum(acc['amount'] for acc in m['accounts'])
            set_item(t, row, 1, format_money(total), align=ALIGN_RIGHT, bold=True)
            by_name = {acc['name']: acc['amount'] for acc in m['accounts']}
            for ci, name in enumerate(self.account_names):
                v = by_name.get(name)
                set_item(t, row, 2 + ci, format_money(v) if v is not None else '', align=ALIGN_RIGHT)
            add_buttons(
                t,
                row,
                2 + len(self.account_names),
                [
                    ('编辑', lambda _=False, m=m: self.open_edit(m)),
                    ('删除', lambda _=False, m=m: self.delete_month(m), True),
                ],
            )

    def open_add(self):
        self._open_form(None)

    def open_edit(self, item):
        self._open_form(item)

    def _open_form(self, item):
        dlg = BalanceFormDialog(self.account_names, data=item, parent=self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        values = dlg.values()
        if not values['date']:
            warn(self, '月份不能为空')
            return
        try:
            repository.balance_save(values['date'], values['accounts'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '保存成功')
        self.load()

    def delete_month(self, item):
        if not confirm(self, '确认删除该月余额?'):
            return
        try:
            repository.balance_delete_month(item['date'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()
