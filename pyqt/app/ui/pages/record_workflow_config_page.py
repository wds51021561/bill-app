from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QColorDialog,
    QDialog,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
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
    format_datetime,
    make_buttons_box,
    notify,
    set_item,
    warn,
)

COMMON_ICONS = [
    '📋', '📝', '✅', '🔄', '📊', '📁', '📄', '🔍',
    '📌', '🚀', '⭐', '💡', '🏗️', '🔧', '📎', '📨',
    '📤', '🔔', '🗂️', '🏁', '⏳', '🎯', '📅', '🔐',
    '👤', '👥', '📈', '💰', '🛡️', '🔗', '📦', '🖊️',
    '✉️', '❤️', '💎', '🎨', '🌐', '⚡', '🎉', '🔖',
]


class WorkflowFormDialog(QDialog):
    def __init__(self, data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle('编辑流程' if data else '新增流程')
        self.setMinimumWidth(560)
        outer = QVBoxLayout(self)
        outer.setSpacing(10)

        form = QFormLayout()
        form.setSpacing(12)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('流程名称')
        form.addRow('名称', self.name_edit)
        outer.addLayout(form)

        outer.addWidget(QLabel('图标'))
        grid_widget = QWidget()
        grid = QGridLayout(grid_widget)
        grid.setSpacing(6)
        self._icon_buttons = {}
        for i, icon in enumerate(COMMON_ICONS):
            b = QPushButton(icon)
            b.setFixedSize(52, 40)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, ico=icon: self._select_icon(ico))
            grid.addWidget(b, i // 8, i % 8)
            self._icon_buttons[icon] = b
        outer.addWidget(grid_widget)

        box = make_buttons_box()
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        outer.addWidget(box)

        self.icon = data.get('icon') or '📋' if data else '📋'
        if data:
            self.name_edit.setText(data.get('name') or '')
        self._highlight()

    def _select_icon(self, icon):
        self.icon = icon
        self._highlight()

    def _highlight(self):
        for icon, b in self._icon_buttons.items():
            b.setProperty('selected', icon == self.icon)
            b.style().unpolish(b)
            b.style().polish(b)

    def values(self):
        return {'name': self.name_edit.text().strip(), 'icon': self.icon}


class SegmentManagerDialog(QDialog):
    def __init__(self, workflow, parent=None):
        super().__init__(parent)
        self.workflow = workflow
        self.setWindowTitle(f'管理状态 - {workflow["name"]}')
        self.resize(640, 460)
        outer = QVBoxLayout(self)
        outer.setSpacing(10)

        top = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('状态名称')
        self.name_edit.setFixedWidth(180)
        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(50, 30)
        self.color_btn.clicked.connect(self.pick_color)
        self.submit_btn = QPushButton('添加')
        self.submit_btn.clicked.connect(self.save_segment)
        top.addWidget(self.name_edit)
        top.addWidget(self.color_btn)
        top.addWidget(self.submit_btn)
        top.addStretch(1)
        outer.addLayout(top)

        self.table = build_table(['排序', '名称', '颜色', '操作'])
        outer.addWidget(self.table)

        self.color = '#1890ff'
        self.editing_id = None
        self.segments = []
        self._apply_color()
        self.load()

    def pick_color(self):
        color = QColorDialog.getColor(QColor(self.color), self, '选择颜色')
        if color.isValid():
            self.color = color.name()
            self._apply_color()

    def _apply_color(self):
        self.color_btn.setStyleSheet(
            f'background-color: {self.color}; border: 1px solid #3d3e42; border-radius: 4px;'
        )

    def load(self):
        self.segments = repository.segment_find_by_workflow(self.workflow['id'])
        t = self.table
        clear_table(t)
        for row, s in enumerate(self.segments):
            t.insertRow(row)
            set_item(t, row, 0, s['sort_order'], align=ALIGN_RIGHT)
            set_item(t, row, 1, s['name'])
            set_item(t, row, 2, s['color'], color=s['color'])
            add_buttons(
                t,
                row,
                3,
                [
                    ('↑', lambda _=False, r=row: self.move(r, -1), False, row > 0),
                    ('↓', lambda _=False, r=row: self.move(r, 1), False, row < len(self.segments) - 1),
                    ('编辑', lambda _=False, s=s: self.edit_segment(s)),
                    ('删除', lambda _=False, s=s: self.delete_segment(s), True),
                ],
            )

    def _reset_form(self):
        self.editing_id = None
        self.name_edit.clear()
        self.color = '#1890ff'
        self._apply_color()
        self.submit_btn.setText('添加')

    def edit_segment(self, segment):
        self.editing_id = segment['id']
        self.name_edit.setText(segment['name'])
        self.color = segment['color']
        self._apply_color()
        self.submit_btn.setText('更新')

    def save_segment(self):
        name = self.name_edit.text().strip()
        if not name:
            warn(self, '请填写名称')
            return
        try:
            if self.editing_id:
                repository.segment_update({'id': self.editing_id, 'name': name, 'color': self.color})
            else:
                repository.segment_create(
                    {
                        'workflow_id': self.workflow['id'],
                        'name': name,
                        'color': self.color,
                        'sort_order': len(self.segments),
                    }
                )
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '保存成功')
        self._reset_form()
        self.load()

    def delete_segment(self, segment):
        if not confirm(self, '确认删除?'):
            return
        try:
            repository.segment_delete(segment['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()

    def move(self, index, direction):
        target = index + direction
        if target < 0 or target >= len(self.segments):
            return
        items = list(self.segments)
        items[index], items[target] = items[target], items[index]
        for i, it in enumerate(items):
            it['sort_order'] = i
        try:
            for it in items:
                repository.segment_update({'id': it['id'], 'sort_order': it['sort_order']})
        except Exception as exc:
            error(self, str(exc))
            return
        self.load()


class WorkflowConfigPage(PageBase):
    def __init__(self, parent=None):
        super().__init__('⚙️ 流程配置', parent)
        add_button(self.action_buttons, '新增流程', self.open_add_wf, primary=True)

        self.table = build_table(['名称', '图标', '创建时间', '操作'])
        self.add_table(self.table)
        self.load()

    def load(self):
        workflows = repository.workflow_find_all()
        t = self.table
        clear_table(t)
        for row, wf in enumerate(workflows):
            t.insertRow(row)
            set_item(t, row, 0, wf['name'])
            set_item(t, row, 1, wf['icon'])
            set_item(t, row, 2, format_datetime(wf['created_at']))
            add_buttons(
                t,
                row,
                3,
                [
                    ('管理状态', lambda _=False, wf=wf: self.manage_segments(wf)),
                    ('编辑', lambda _=False, wf=wf: self.edit_wf(wf)),
                    ('删除', lambda _=False, wf=wf: self.delete_wf(wf), True),
                ],
            )

    def open_add_wf(self):
        self._open_wf_form(None)

    def edit_wf(self, workflow):
        self._open_wf_form(workflow)

    def _open_wf_form(self, workflow):
        dlg = WorkflowFormDialog(data=workflow, parent=self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        values = dlg.values()
        if not values['name']:
            warn(self, '请填写名称')
            return
        try:
            if workflow:
                values['id'] = workflow['id']
                repository.workflow_update(values)
            else:
                repository.workflow_create(values)
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '保存成功')
        self.load()

    def delete_wf(self, workflow):
        if not confirm(self, '确认删除该流程类型?'):
            return
        try:
            repository.workflow_delete(workflow['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load()

    def manage_segments(self, workflow):
        dlg = SegmentManagerDialog(workflow, parent=self)
        dlg.exec()
