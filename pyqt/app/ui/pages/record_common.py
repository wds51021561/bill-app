from PyQt6.QtWidgets import QDialog, QVBoxLayout

from ... import repository
from ..common import build_table, clear_table, format_datetime, set_item


def load_workflows_with_segments():
    workflows = repository.workflow_find_all()
    segments = {}
    for wf in workflows:
        segments[wf['id']] = repository.segment_find_by_workflow(wf['id'])
    return workflows, segments


class LogDialog(QDialog):
    def __init__(self, record_title, record_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f'状态日志 - {record_title}')
        self.resize(700, 420)
        lay = QVBoxLayout(self)
        self.table = build_table(['时间', '从', '到', '备注'])
        lay.addWidget(self.table)
        self._load(record_id)

    def _load(self, record_id):
        logs = repository.log_find_by_record(record_id)
        t = self.table
        clear_table(t)
        for row, lg in enumerate(logs):
            t.insertRow(row)
            set_item(t, row, 0, format_datetime(lg['created_at']))
            if lg.get('from_segment'):
                set_item(t, row, 1, lg['from_segment']['name'], color=lg['from_segment']['color'])
            else:
                set_item(t, row, 1, '-')
            if lg.get('to_segment'):
                set_item(t, row, 2, lg['to_segment']['name'], color=lg['to_segment']['color'])
            else:
                set_item(t, row, 2, '-')
            set_item(t, row, 3, lg.get('note') or '')
