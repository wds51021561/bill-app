from PyQt6.QtWidgets import QComboBox, QLabel

from ... import repository
from ..common import (
    PageBase,
    add_button,
    add_buttons,
    build_table,
    clear_table,
    error,
    format_datetime,
    notify,
    set_item,
)
from .record_common import LogDialog, load_workflows_with_segments


class RecordArchivedPage(PageBase):
    def __init__(self, parent=None):
        super().__init__('📦 归档记录', parent)

        self.workflow_filter = QComboBox()
        self.workflow_filter.addItem('全部', None)
        self.workflow_filter.currentIndexChanged.connect(self.load_records)
        self.workflow_filter.setMinimumWidth(170)
        self.add_filter(QLabel('流程类型'))
        self.add_filter(self.workflow_filter)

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
        self.records = repository.record_find_all(workflow_id=wf_id, is_archived=1)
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
            add_buttons(
                t,
                row,
                4,
                [
                    ('取消归档', lambda _=False, r=r: self.unarchive(r)),
                    ('日志', lambda _=False, r=r: self.open_log(r)),
                ],
            )

    def unarchive(self, record):
        try:
            repository.record_unarchive(record['id'])
        except Exception as exc:
            error(self, str(exc))
            return
        notify(self, '取消归档成功')
        self.load_records()

    def open_log(self, record):
        dlg = LogDialog(record['title'], record['id'], parent=self)
        dlg.exec()
