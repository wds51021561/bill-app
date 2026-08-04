from datetime import date, datetime, timedelta
from pathlib import Path

from .database import get_db


def fmt_date(v):
    if v is None or v == '':
        return ''
    if isinstance(v, bool):
        return ''
    if isinstance(v, (int, float)):
        d = datetime(1899, 12, 30) + timedelta(days=int(v))
        return d.strftime('%Y-%m-%d')
    if isinstance(v, datetime):
        return v.strftime('%Y-%m-%d')
    if isinstance(v, date):
        return v.strftime('%Y-%m-%d')
    s = str(v).strip()
    if not s:
        return ''
    try:
        return datetime.fromisoformat(s[:10].replace('/', '-')).strftime('%Y-%m-%d')
    except ValueError:
        return ''


def _load_sheets(file_path):
    path = Path(file_path)
    sheets = {}
    if path.suffix.lower() == '.xls':
        import xlrd

        book = xlrd.open_workbook(str(path))
        for sh in book.sheets():
            sheets[sh.name] = [sh.row_values(i) for i in range(sh.nrows)]
    else:
        from openpyxl import load_workbook

        book = load_workbook(str(path), data_only=True)
        for name in book.sheetnames:
            ws = book[name]
            sheets[name] = [list(row) for row in ws.iter_rows(values_only=True)]
    return sheets


def _rows_to_dicts(matrix):
    if not matrix:
        return []
    headers = matrix[0]
    out = []
    for row in matrix[1:]:
        d = {}
        for i, h in enumerate(headers):
            if h is None:
                continue
            d[str(h).strip()] = row[i] if i < len(row) else None
        out.append(d)
    return out


def import_excel(file_path):
    imported = 0
    failed = 0
    db = get_db()
    sheets = _load_sheets(file_path)

    if '大额开销' in sheets:
        for row in _rows_to_dicts(sheets['大额开销']):
            try:
                db.execute(
                    'INSERT INTO expense (month_date, date, category, name, amount, remark, flag) '
                    'VALUES (?,?,?,?,?,?,?)',
                    (
                        fmt_date(row.get('年月')),
                        fmt_date(row.get('日期')),
                        str(row.get('类别') or ''),
                        str(row.get('名称') or ''),
                        float(row.get('金额') or 0),
                        str(row.get('备注')) if row.get('备注') is not None and str(row.get('备注')) else None,
                        str(row.get('标记')) if row.get('标记') is not None and str(row.get('标记')) else None,
                    ),
                )
                imported += 1
            except Exception:
                failed += 1

    if '账本' in sheets:
        data = sheets['账本']
        if data and data[0]:
            headers = [str(h) if h is not None else '' for h in data[0]]
            account_names = [h.strip() for h in headers[1:-3] if h and h.strip()]
            for name in account_names:
                existing = db.query_one('SELECT id FROM account WHERE name=?', (name,))
                if not existing:
                    db.execute('INSERT INTO account (name, sort_order) VALUES (?,0)', (name,))
            for i in range(1, len(data)):
                row = data[i]
                if not row or row[0] in (None, ''):
                    continue
                date_str = fmt_date(row[0])
                if not date_str:
                    continue
                for j in range(1, len(headers) - 2):
                    account_name = headers[j]
                    if not account_name or not account_name.strip():
                        continue
                    try:
                        amount = float(row[j]) if j < len(row) and row[j] is not None else 0.0
                        existing = db.query_one(
                            'SELECT id FROM account_balance WHERE date=? AND account_name=?',
                            (date_str, account_name),
                        )
                        if existing:
                            db.execute('UPDATE account_balance SET amount=? WHERE id=?', (amount, existing['id']))
                        else:
                            db.execute(
                                'INSERT INTO account_balance (date, account_name, amount) VALUES (?,?,?)',
                                (date_str, account_name, amount),
                            )
                        imported += 1
                    except Exception:
                        failed += 1

    if '枚举' in sheets:
        for row in sheets['枚举']:
            values = [v for v in row if v is not None and str(v).strip()]
            for i, v in enumerate(values):
                name = str(v).strip()
                if not name:
                    continue
                try:
                    existing = db.query_one('SELECT id FROM expense_category WHERE name=?', (name,))
                    if not existing:
                        db.execute(
                            'INSERT INTO expense_category (name, sort_order) VALUES (?,?)', (name, i)
                        )
                        imported += 1
                except Exception:
                    failed += 1

    if 'Sheet1' in sheets:
        for row in _rows_to_dicts(sheets['Sheet1']):
            name = str(row.get('名称') or row.get('name') or '')
            if not name:
                continue
            try:
                db.execute(
                    'INSERT INTO asset (name, category, price, status) VALUES (?,?,?,?)',
                    (
                        name,
                        str(row.get('类别') or row.get('category') or ''),
                        float(row.get('价格') or row.get('price') or 0),
                        str(row.get('状态') or row.get('status') or ''),
                    ),
                )
                imported += 1
            except Exception:
                failed += 1

    return {
        'imported': imported,
        'failed': failed,
        'message': f'导入完成：成功 {imported} 条，失败 {failed} 条',
    }
