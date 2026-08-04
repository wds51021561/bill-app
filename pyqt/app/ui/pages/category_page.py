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


class CategoryPage(PageBase):
    def __init__(self, parent=None):
        super().__init__('🏷️ 消费类别', parent)
        add_button(self.action_buttons, '新增类别', self.open_add, primary=True)

        self.table = build_table(['ID', '类别名称', '排序', '操作'])
        self.add_table(self.table)
        self.load()

    def load(self):
        categories = repository.category_find_all()
        t = self.table
        clear_table(t)
        for row, c in enumerate(categories):
            t.insertRow(row)
            set_item(t, row, 0, c['id'], align=ALIGN_RIGHT)
            set_item(t, row, 1, c['name'])
            set_item(t, row, 2, c['sort_order'], align=ALIGN_RIGHT)
            add_buttons(
                t,
                row,
                3,
                [('删除', lambda _=False, c=c: self.delete_category(c), True)],
            )

    def open_add(self):
        dlg = QDialog(self)
        dlg.setWindowTitle('新增类别')
        dlg.setMinimumWidth(360)
        form = QFormLayout(dlg)
        form.setSpacing(12)
        name_edit = QLineEdit()
        name_edit.setPlaceholderText('输入类别名称')
        form.addRow('类别名称', name_edit)
        box = make_buttons_box()
        box.accepted.connect(dlg.accept)
        box.rejected.connect(dlg.reject)
        form.addRow(box)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        name = name_edit.text().strip()
        if not name:
            warn(self, '类别名称不能为空')
            return
        try:
            repository.category_create(name, len(repository.category_find_all()))
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '创建成功')
        self.load()

    def delete_category(self, category):
        if not confirm(self, '确认删除该类别?'):
            return
        try:
            repository.category_delete(category['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()
