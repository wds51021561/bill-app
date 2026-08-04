import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, str(Path(__file__).resolve().parent))


def _check(name, fn):
    try:
        fn()
        print(f'[OK] {name}')
    except Exception as exc:
        print(f'[FAIL] {name}: {exc}')
        raise


def main():
    tmp_dir = Path(tempfile.mkdtemp(prefix='bill_app_test_'))
    db_path = tmp_dir / 'test.db'

    from app.database import init_db

    init_db(db_path)
    from app import repository

    def t_account():
        a1 = repository.account_create('支付宝', 0)
        repository.account_create('微信', 1)
        assert len(repository.account_find_all()) == 2
        repository.account_delete(a1['id'])
        assert len(repository.account_find_all()) == 1

    def t_category():
        c1 = repository.category_create('餐饮', 0)
        repository.category_create('交通', 1)
        assert len(repository.category_find_all()) == 2
        repository.category_delete(c1['id'])
        assert len(repository.category_find_all()) == 1

    def t_expense():
        e = repository.expense_create(
            {
                'month_date': '2026-07-01',
                'date': '2026-07-15',
                'category': '餐饮',
                'name': '午饭',
                'amount': 35.5,
                'remark': None,
                'flag': None,
            }
        )
        assert e['id'] > 0
        found = repository.expense_find_all(month_date='2026-07-01')
        assert len(found) == 1 and found[0]['name'] == '午饭'
        repository.expense_update({'id': e['id'], 'amount': 40.0})
        assert repository.expense_find_by_id(e['id'])['amount'] == 40.0
        stats = repository.expense_statistics(month_date='2026-07-01')
        assert stats['total'] == 40.0 and stats['count'] == 1
        repository.expense_delete(e['id'])
        assert repository.expense_find_all() == []

    def t_balance():
        repository.balance_save(
            '2026-07-01',
            [{'name': '支付宝', 'amount': 100.0}, {'name': '微信', 'amount': 200.0}],
        )
        all_ = repository.balance_find_all()
        assert len(all_) == 1 and all_[0]['date'] == '2026-07-01'
        repository.balance_save('2026-07-01', [{'name': '支付宝', 'amount': 999.0}])
        updated = repository.balance_find_all()[0]
        assert any(a['name'] == '支付宝' and a['amount'] == 999.0 for a in updated['accounts'])
        repository.balance_delete_month('2026-07-01')
        assert repository.balance_find_all() == []

    def t_asset():
        a = repository.asset_create({'name': 'iPhone', 'category': '手机', 'price': 6999, 'status': '在用'})
        assert repository.asset_find_all()[0]['name'] == 'iPhone'
        repository.asset_update({'id': a['id'], 'price': 6500})
        assert repository.asset_find_all()[0]['price'] == 6500
        repository.asset_delete(a['id'])
        assert repository.asset_find_all() == []

    def t_record():
        wf = repository.workflow_create({'name': '测试流程', 'icon': '📋'})
        s1 = repository.segment_create(
            {'workflow_id': wf['id'], 'name': '待办', 'sort_order': 0, 'color': '#1890ff'}
        )
        s2 = repository.segment_create(
            {'workflow_id': wf['id'], 'name': '进行中', 'sort_order': 1, 'color': '#ff9900'}
        )
        r = repository.record_create(
            {'workflow_id': wf['id'], 'title': '任务A', 'description': None, 'current_segment_id': s1['id']}
        )
        updated = repository.record_change_status(r['id'], s2['id'], note='进入进行中')
        assert updated['current_segment_id'] == s2['id']
        assert updated['current_segment']['name'] == '进行中'
        logs = repository.log_find_by_record(r['id'])
        assert len(logs) == 1 and logs[0]['to_segment']['name'] == '进行中'
        repository.record_archive(r['id'])
        assert repository.record_find_all(is_archived=1)[0]['title'] == '任务A'
        repository.record_unarchive(r['id'])
        assert repository.record_find_all(is_archived=1) == []
        repository.record_delete(r['id'])
        repository.segment_delete(s1['id'])
        repository.segment_delete(s2['id'])
        repository.workflow_delete(wf['id'])

    def t_import():
        from openpyxl import Workbook

        from app.excel_import import import_excel

        xlsx_path = tmp_dir / 'test.xlsx'
        wb = Workbook()
        ws1 = wb.active
        ws1.title = '大额开销'
        ws1.append(['年月', '日期', '类别', '名称', '金额', '备注', '标记'])
        ws1.append(['2026-07', '2026-07-01', '餐饮', '聚餐', 200, '备注', '★'])
        ws2 = wb.create_sheet('账本')
        ws2.append(['日期', '支付宝', '微信', '合计', '说明', '备注'])
        ws2.append(['2026-07-01', 5000, 3000, 8000, '', ''])
        ws3 = wb.create_sheet('枚举')
        ws3.append(['餐饮', '交通', '购物'])
        ws4 = wb.create_sheet('Sheet1')
        ws4.append(['名称', '类别', '价格', '状态'])
        ws4.append(['iPad', '平板', 3999, '在用'])
        wb.save(xlsx_path)

        res = import_excel(str(xlsx_path))
        assert res['imported'] >= 4
        assert len(repository.expense_find_all()) == 1
        assert set(repository.balance_find_accounts()) == {'支付宝', '微信'}
        assert len(repository.category_find_all()) >= 3
        assert len(repository.asset_find_all()) == 1

    def t_window():
        from PyQt6.QtWidgets import QApplication

        from app.ui.main_window import MainWindow
        from app.ui.theme import DARK_QSS

        app = QApplication.instance() or QApplication(sys.argv)
        app.setStyle('Fusion')
        app.setStyleSheet(DARK_QSS)
        win = MainWindow()
        win.show()
        app.processEvents()
        assert win.pages.count() == 8

    _check('账户 CRUD', t_account)
    _check('类别 CRUD', t_category)
    _check('消费记录 CRUD+统计', t_expense)
    _check('账户余额', t_balance)
    _check('资产 CRUD', t_asset)
    _check('流程/状态/日志', t_record)
    _check('Excel 导入', t_import)
    _check('主窗口构建', t_window)
    print('\n全部自检通过')


if __name__ == '__main__':
    main()
