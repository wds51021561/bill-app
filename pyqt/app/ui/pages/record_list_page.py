from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
)

from ... import repository
from ..common import (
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
from .record_common import LogDialog, load_workflows_with_segments


class RecordListPage(PageBase):
    def __init__(self, parent=None):
        super().__init__('📋 流程记录', parent)

        self.workflow_filter = QComboBox()
        self.workflow_filter.addItem('全部', None)
        self.workflow_filter.currentIndexChanged.connect(self.load_records)
        self.workflow_filter.setMinimumWidth(170)
        self.add_filter(QLabel('流程类型'))
        self.add_filter(self.workflow_filter)

        add_button(self.action_buttons, '新增记录', self.open_add, primary=True)

        self.table = build_table(['流程类型', '标题', '当前状态', '更新时间', '操作'])
        self.add_table(self.table)
        self.workflows = []
        self.segments = {}
        self.load_workflows()

    def load_workflows(self):
        self.workflows, self.segments = load_workflows_with_segments()
        self.workflow_filter.blockSignals(True)
        current = self.workflow_filter.currentData()
        self.workflow_filter.clear()
        self.workflow_filter.addItem('全部', None)
        for wf in self.workflows:
            self.workflow_filter.addItem(f"{wf['icon']} {wf['name']}", wf['id'])
        idx = self.workflow_filter.findData(current)
        if idx < 0 and self.workflows:
            idx = 1
        self.workflow_filter.setCurrentIndex(idx if idx >= 0 else 0)
        self.workflow_filter.blockSignals(False)
        self.load_records()

    def load_records(self):
        wf_id = self.workflow_filter.currentData()
        self.records = repository.record_find_all(workflow_id=wf_id, is_archived=0)
        self._render()

    def _render(self):
        t = self.table
        clear_table(t)
        for row, r in enumerate(self.records):
            t.insertRow(row)
            wf = next((w for w in self.workflows if w['id'] == r['workflow_id']), None)
            set_item(t, row, 0, f"{wf['icon']} {wf['name']}" if wf else '-')
            set_item(t, row, 1, r['title'])
            seg = r.get('current_segment')
            if seg:
                set_item(t, row, 2, seg['name'], color=seg['color'])
            else:
                set_item(t, row, 2, '未知', color='#86909c')
            set_item(t, row, 3, format_datetime(r['updated_at']))
            segs = self.segments.get(r['workflow_id'], [])
            idx = next((i for i, s in enumerate(segs) if s['id'] == r['current_segment_id']), -1)
            can_prev = idx > 0
            can_next = 0 <= idx < len(segs) - 1
            add_buttons(
                t,
                row,
                4,
                [
                    ('上一步', lambda _=False, r=r: self.step(r, -1), False, can_prev),
                    ('下一步', lambda _=False, r=r: self.step(r, 1), False, can_next),
                    ('跳转', lambda _=False, r=r: self.open_jump(r)),
                    ('归档', lambda _=False, r=r: self.archive(r)),
                    ('日志', lambda _=False, r=r: self.open_log(r)),
                    ('删除', lambda _=False, r=r: self.delete_record(r), True),
                ],
            )

    def _segs(self, record):
        return self.segments.get(record['workflow_id'], [])

    def _idx(self, record):
        return next(
            (i for i, s in enumerate(self._segs(record)) if s['id'] == record['current_segment_id']),
            -1,
        )

    def step(self, record, direction):
        segs = self._segs(record)
        target = self._idx(record) + direction
        if target < 0 or target >= len(segs):
            return
        self.change_status(record, segs[target]['id'], '状态已更新')

    def change_status(self, record, to_segment_id, msg):
        try:
            repository.record_change_status(record['id'], to_segment_id)
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, msg)
        self.load_records()

    def open_jump(self, record):
        segs = self._segs(record)
        if not segs:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle('跳转状态')
        dlg.setMinimumWidth(360)
        form = QFormLayout(dlg)
        form.setSpacing(12)
        combo = QComboBox()
        for s in segs:
            combo.addItem(s['name'], s['id'])
        idx = self._idx(record)
        combo.setCurrentIndex(idx if idx >= 0 else 0)
        form.addRow('目标状态', combo)
        box = make_buttons_box()
        box.accepted.connect(dlg.accept)
        box.rejected.connect(dlg.reject)
        form.addRow(box)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        target = combo.currentData()
        if target:
            self.change_status(record, target, '状态已跳转')

    def archive(self, record):
        try:
            repository.record_archive(record['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '归档成功')
        self.load_records()

    def delete_record(self, record):
        if not confirm(self, '确认删除?'):
            return
        try:
            repository.record_delete(record['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '删除成功')
        self.load_records()

    def open_log(self, record):
        dlg = LogDialog(record['title'], record['id'], parent=self)
        dlg.exec()

    def open_add(self):
        dlg = QDialog(self)
        dlg.setWindowTitle('新增记录')
        dlg.setMinimumWidth(420)
        form = QFormLayout(dlg)
        form.setSpacing(12)
        wf_combo = QComboBox()
        for wf in self.workflows:
            wf_combo.addItem(f"{wf['icon']} {wf['name']}", wf['id'])
        title_edit = QLineEdit()
        title_edit.setPlaceholderText('记录标题')
        desc_edit = QPlainTextEdit()
        desc_edit.setPlaceholderText('备注信息')
        desc_edit.setFixedHeight(80)
        form.addRow('流程类型', wf_combo)
        form.addRow('标题', title_edit)
        form.addRow('备注', desc_edit)
        box = make_buttons_box()
        box.accepted.connect(dlg.accept)
        box.rejected.connect(dlg.reject)
        form.addRow(box)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        title = title_edit.text().strip()
        if not title:
            warn(self, '请填写标题')
            return
        wf_id = wf_combo.currentData()
        segs = self.segments.get(wf_id, [])
        first_seg_id = segs[0]['id'] if segs else 0
        try:
            repository.record_create(
                {
                    'workflow_id': wf_id or 0,
                    'title': title,
                    'description': desc_edit.toPlainText().strip() or None,
                    'current_segment_id': first_seg_id,
                }
            )
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '创建成功')
        self.load_records()
