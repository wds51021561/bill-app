from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QLineEdit,
)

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
    format_money0,
)

STATUS_OPTIONS = ['在用', '废弃', '损坏', '丢失', '送人', '出售']
STATUS_COLORS = {
    '在用': '#00b42a',
    '损坏': '#f53f3f',
    '废弃': '#86909c',
    '丢失': '#86909c',
    '送人': '#86909c',
    '出售': '#86909c',
}


class AssetFormDialog(QDialog):
    def __init__(self, data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle('编辑资产' if data else '新增资产')
        self.setMinimumWidth(420)
        form = QFormLayout(self)
        form.setSpacing(12)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('资产名称')
        self.category_edit = QLineEdit()
        self.category_edit.setPlaceholderText('类别')
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0.0, 999999999.0)
        self.price_spin.setDecimals(0)
        self.status_combo = QComboBox()
        for s in STATUS_OPTIONS:
            self.status_combo.addItem(s, s)
        form.addRow('名称', self.name_edit)
        form.addRow('类别', self.category_edit)
        form.addRow('价格', self.price_spin)
        form.addRow('状态', self.status_combo)
        box = make_buttons_box()
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        form.addRow(box)
        if data:
            self.name_edit.setText(data.get('name') or '')
            self.category_edit.setText(data.get('category') or '')
            self.price_spin.setValue(float(data.get('price') or 0))
            idx = self.status_combo.findData(data.get('status'))
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)

    def values(self):
        return {
            'name': self.name_edit.text().strip(),
            'category': self.category_edit.text().strip(),
            'price': self.price_spin.value(),
            'status': self.status_combo.currentData() or '在用',
        }


class AssetPage(PageBase):
    def __init__(self, parent=None):
        super().__init__('📱 数码资产', parent)
        add_button(self.action_buttons, '新增资产', self.open_add, primary=True)

        self.status_filter = QComboBox()
        self.status_filter.addItem('全部', None)
        for s in STATUS_OPTIONS:
            self.status_filter.addItem(s, s)
        self.status_filter.currentIndexChanged.connect(self.load)
        self.status_filter.setMinimumWidth(150)
        self.add_filter(QLabel('状态'))
        self.add_filter(self.status_filter)

        self.table = build_table(['名称', '类别', '价格', '状态', '操作'])
        self.add_table(self.table)
        self.load()

    def load(self):
        assets = repository.asset_find_all()
        f = self.status_filter.currentData()
        if f:
            assets = [a for a in assets if a['status'] == f]
        t = self.table
        clear_table(t)
        for row, a in enumerate(assets):
            t.insertRow(row)
            set_item(t, row, 0, a['name'])
            set_item(t, row, 1, a['category'])
            set_item(t, row, 2, format_money0(a['price']), align=ALIGN_RIGHT)
            set_item(t, row, 3, a['status'], color=STATUS_COLORS.get(a['status'], '#86909c'))
            add_buttons(
                t,
                row,
                4,
                [
                    ('编辑', lambda _=False, a=a: self.open_edit(a)),
                    ('删除', lambda _=False, a=a: self.delete_asset(a), True),
                ],
            )

    def open_add(self):
        self._open_form(None)

    def open_edit(self, item):
        self._open_form(item)

    def _open_form(self, item):
        dlg = AssetFormDialog(data=item, parent=self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        values = dlg.values()
        if not values['name'] or not values['category']:
            warn(self, '名称和类别不能为空')
            return
        try:
            if item:
                values['id'] = item['id']
                repository.asset_update(values)
            else:
                repository.asset_create(values)
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '保存成功')
        self.load()

    def delete_asset(self, asset):
        if not confirm(self, '确认删除该资产?'):
            return
        try:
            repository.asset_delete(asset['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()
