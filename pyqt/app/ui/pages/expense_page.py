from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
)

from ... import repository
from ...excel_import import import_excel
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
    format_money,
    info,
    make_buttons_box,
    make_date_edit,
    make_month_edit,
    notify,
    set_item,
    warn,
)


class ExpenseFormDialog(QDialog):
    def __init__(self, categories, data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle('编辑消费记录' if data else '新增消费记录')
        self.setMinimumWidth(420)
        form = QFormLayout(self)
        form.setSpacing(12)

        self.month_edit = make_month_edit()
        self.date_edit = make_date_edit(QDate.currentDate())
        self.cat_combo = QComboBox()
        for c in categories:
            self.cat_combo.addItem(c['name'], c['name'])
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('消费名称')
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.0, 999999999.0)
        self.amount_spin.setDecimals(2)
        self.remark_edit = QLineEdit()
        self.remark_edit.setPlaceholderText('备注（可选）')
        self.flag_edit = QLineEdit()
        self.flag_edit.setPlaceholderText('标记（可选）')

        form.addRow('月份', self.month_edit)
        form.addRow('日期', self.date_edit)
        form.addRow('类别', self.cat_combo)
        form.addRow('名称', self.name_edit)
        form.addRow('金额', self.amount_spin)
        form.addRow('备注', self.remark_edit)
        form.addRow('标记', self.flag_edit)
        box = make_buttons_box()
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        form.addRow(box)

        if data:
            if data.get('month_date'):
                d = QDate.fromString(data['month_date'][:7], 'yyyy-MM')
                if d.isValid():
                    self.month_edit.setDate(d)
            if data.get('date'):
                d = QDate.fromString(data['date'][:10], 'yyyy-MM-dd')
                if d.isValid():
                    self.date_edit.setDate(d)
            idx = self.cat_combo.findData(data.get('category'))
            if idx >= 0:
                self.cat_combo.setCurrentIndex(idx)
            self.name_edit.setText(data.get('name') or '')
            self.amount_spin.setValue(float(data.get('amount') or 0))
            self.remark_edit.setText(data.get('remark') or '')
            self.flag_edit.setText(data.get('flag') or '')

    def values(self):
        return {
            'month_date': self.month_edit.date().toString('yyyy-MM') + '-01',
            'date': self.date_edit.date().toString('yyyy-MM-dd'),
            'category': self.cat_combo.currentData() or '',
            'name': self.name_edit.text().strip(),
            'amount': self.amount_spin.value(),
            'remark': self.remark_edit.text().strip(),
            'flag': self.flag_edit.text().strip(),
        }


class ExpensePage(PageBase):
    def __init__(self, parent=None):
        super().__init__('💰 消费记录', parent)
        add_button(self.action_buttons, '新增', self.open_add, primary=True)
        add_button(self.action_buttons, '导入 Excel', self.handle_import)

        self.month_filter = ClearableMonthPicker()
        self.month_filter.changed.connect(self.load)
        self.cat_filter = QComboBox()
        self.cat_filter.addItem('全部', None)
        self.cat_filter.currentIndexChanged.connect(self.load)
        self.cat_filter.setMinimumWidth(150)

        self.add_filter(QLabel('月份'))
        self.add_filter(self.month_filter)
        self.add_filter(QLabel('类别'))
        self.add_filter(self.cat_filter)

        self.table = build_table(['日期', '类别', '名称', '金额', '备注', '标记', '操作'])
        self.add_table(self.table)

        self.categories = []
        self.load()

    def load(self):
        month = self.month_filter.value()
        cat = self.cat_filter.currentData()
        params = {}
        if month:
            params['month_date'] = month + '-01'
        if cat:
            params['category'] = cat
        self.categories = repository.category_find_all()
        expenses = repository.expense_find_all(**params)
        stats = repository.expense_statistics(month_date=params.get('month_date'))
        self._reload_categories()
        self._render(expenses, stats)

    def _reload_categories(self):
        self.cat_filter.blockSignals(True)
        current = self.cat_filter.currentData()
        self.cat_filter.clear()
        self.cat_filter.addItem('全部', None)
        for c in self.categories:
            self.cat_filter.addItem(c['name'], c['name'])
        idx = self.cat_filter.findData(current)
        self.cat_filter.setCurrentIndex(idx if idx >= 0 else 0)
        self.cat_filter.blockSignals(False)

    def _render(self, expenses, stats):
        t = self.table
        clear_table(t)
        for row, e in enumerate(expenses):
            t.insertRow(row)
            set_item(t, row, 0, e['date'])
            set_item(t, row, 1, e['category'])
            set_item(t, row, 2, e['name'])
            color = '#f53f3f' if e['amount'] > 0 else '#00b42a'
            set_item(t, row, 3, format_money(e['amount']), align=ALIGN_RIGHT, color=color)
            set_item(t, row, 4, e.get('remark') or '')
            set_item(t, row, 5, e.get('flag') or '')
            add_buttons(
                t,
                row,
                6,
                [
                    ('编辑', lambda _=False, e=e: self.open_edit(e)),
                    ('删除', lambda _=False, e=e: self.delete_expense(e), True),
                ],
            )
        items = []
        if stats['total'] > 0:
            items.append(('总计', format_money(stats['total'])))
            for cat, amount in stats['byCategory'].items():
                items.append((cat, format_money(amount)))
        self.set_stats(items)

    def open_add(self):
        self._open_form(None)

    def open_edit(self, item):
        self._open_form(item)

    def _open_form(self, item):
        dlg = ExpenseFormDialog(self.categories, data=item, parent=self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        values = dlg.values()
        if not values['name'] or not values['category']:
            warn(self, '名称和类别不能为空')
            return
        try:
            if item:
                values['id'] = item['id']
                repository.expense_update(values)
            else:
                repository.expense_create(values)
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '保存成功')
        self.load()

    def delete_expense(self, item):
        if not confirm(self, '确认删除?'):
            return
        try:
            repository.expense_delete(item['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()

    def handle_import(self):
        path, _ = QFileDialog.getOpenFileName(
            self, '选择 Excel 文件', '', 'Excel 文件 (*.xlsx *.xls)'
        )
        if not path:
            return
        try:
            result = import_excel(path)
        except Exception as exc:
            error(self, f'导入 Excel 失败\n{exc}')
            return
        info(self, result['message'])
        self.load()
