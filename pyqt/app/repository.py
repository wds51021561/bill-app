from .database import get_db


class NotFoundError(Exception):
    pass


def _all(sql, params=()):
    return [dict(r) for r in get_db().query(sql, params)]


def _one(sql, params=()):
    r = get_db().query_one(sql, params)
    return dict(r) if r else None


def expense_find_by_id(rid):
    return _one('SELECT * FROM expense WHERE id=?', (rid,))


def expense_create(data):
    cur = get_db().execute(
        'INSERT INTO expense (month_date, date, category, name, amount, remark, flag) '
        'VALUES (?,?,?,?,?,?,?)',
        (
            data.get('month_date') or '',
            data.get('date') or '',
            data.get('category') or '',
            data.get('name') or '',
            float(data.get('amount') or 0),
            data.get('remark') or None,
            data.get('flag') or None,
        ),
    )
    return expense_find_by_id(cur.lastrowid)


def expense_update(data):
    existing = expense_find_by_id(data.get('id'))
    if existing is None:
        raise NotFoundError('消费记录不存在')
    fields = ('month_date', 'date', 'category', 'name', 'amount', 'remark', 'flag')
    merged = dict(existing)
    for f in fields:
        if f in data:
            merged[f] = data[f]
    get_db().execute(
        'UPDATE expense SET month_date=?, date=?, category=?, name=?, amount=?, remark=?, flag=? WHERE id=?',
        (
            merged['month_date'],
            merged['date'],
            merged['category'],
            merged['name'],
            float(merged['amount'] or 0),
            merged['remark'],
            merged['flag'],
            existing['id'],
        ),
    )
    return expense_find_by_id(existing['id'])


def expense_delete(rid):
    cur = get_db().execute('DELETE FROM expense WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('消费记录不存在')


def expense_find_all(month_date=None, category=None):
    sql = 'SELECT * FROM expense'
    conds, vals = [], []
    if month_date:
        conds.append('month_date=?')
        vals.append(month_date)
    if category:
        conds.append('category=?')
        vals.append(category)
    if conds:
        sql += ' WHERE ' + ' AND '.join(conds)
    sql += ' ORDER BY date DESC'
    return _all(sql, vals)


def expense_statistics(month_date=None):
    sql = 'SELECT category, amount FROM expense'
    conds, vals = [], []
    if month_date:
        conds.append('month_date=?')
        vals.append(month_date)
    if conds:
        sql += ' WHERE ' + ' AND '.join(conds)
    rows = get_db().query(sql, vals)
    by_category = {}
    total = 0.0
    for r in rows:
        by_category[r['category']] = by_category.get(r['category'], 0.0) + r['amount']
        total += r['amount']
    return {'byCategory': by_category, 'total': total, 'count': len(rows)}


def account_find_by_id(rid):
    return _one('SELECT * FROM account WHERE id=?', (rid,))


def account_create(name, sort_order=0):
    cur = get_db().execute(
        'INSERT INTO account (name, sort_order) VALUES (?,?)', (name, sort_order or 0)
    )
    return account_find_by_id(cur.lastrowid)


def account_delete(rid):
    cur = get_db().execute('DELETE FROM account WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('账户不存在')


def account_find_all():
    return _all('SELECT * FROM account ORDER BY sort_order ASC')


def category_find_by_id(rid):
    return _one('SELECT * FROM expense_category WHERE id=?', (rid,))


def category_create(name, sort_order=0):
    cur = get_db().execute(
        'INSERT INTO expense_category (name, sort_order) VALUES (?,?)', (name, sort_order or 0)
    )
    return category_find_by_id(cur.lastrowid)


def category_delete(rid):
    cur = get_db().execute('DELETE FROM expense_category WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('类别不存在')


def category_find_all():
    return _all('SELECT * FROM expense_category ORDER BY sort_order ASC')


def asset_find_by_id(rid):
    return _one('SELECT * FROM asset WHERE id=?', (rid,))


def asset_create(data):
    cur = get_db().execute(
        'INSERT INTO asset (name, category, price, status) VALUES (?,?,?,?)',
        (
            data.get('name') or '',
            data.get('category') or '',
            float(data.get('price') or 0),
            data.get('status') or '',
        ),
    )
    return asset_find_by_id(cur.lastrowid)


def asset_update(data):
    existing = asset_find_by_id(data.get('id'))
    if existing is None:
        raise NotFoundError('资产不存在')
    fields = ('name', 'category', 'price', 'status')
    merged = dict(existing)
    for f in fields:
        if f in data:
            merged[f] = data[f]
    get_db().execute(
        'UPDATE asset SET name=?, category=?, price=?, status=? WHERE id=?',
        (
            merged['name'],
            merged['category'],
            float(merged['price'] or 0),
            merged['status'],
            existing['id'],
        ),
    )
    return asset_find_by_id(existing['id'])


def asset_delete(rid):
    cur = get_db().execute('DELETE FROM asset WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('资产不存在')


def asset_find_all():
    return _all('SELECT * FROM asset ORDER BY created_at DESC')


def balance_save(date, accounts):
    for acc in accounts:
        existing = get_db().query_one(
            'SELECT id FROM account_balance WHERE date=? AND account_name=?', (date, acc['name'])
        )
        amount = float(acc.get('amount') or 0)
        if existing:
            get_db().execute(
                'UPDATE account_balance SET amount=? WHERE id=?', (amount, existing['id'])
            )
        else:
            get_db().execute(
                'INSERT INTO account_balance (date, account_name, amount) VALUES (?,?,?)',
                (date, acc['name'], amount),
            )


def balance_delete_month(date):
    get_db().execute('DELETE FROM account_balance WHERE date=?', (date,))


def balance_find_all():
    rows = get_db().query('SELECT * FROM account_balance ORDER BY date DESC, account_name ASC')
    grouped = {}
    for r in rows:
        grouped.setdefault(r['date'], []).append({'name': r['account_name'], 'amount': r['amount']})
    return [{'date': d, 'accounts': grouped[d]} for d in grouped]


def balance_find_accounts():
    return [r['name'] for r in get_db().query('SELECT name FROM account ORDER BY sort_order ASC')]


def workflow_find_by_id(rid):
    return _one('SELECT * FROM tf_record_workflow WHERE id=?', (rid,))


def workflow_create(data):
    cur = get_db().execute(
        'INSERT INTO tf_record_workflow (name, icon) VALUES (?,?)',
        (data.get('name') or '', data.get('icon') or ''),
    )
    return workflow_find_by_id(cur.lastrowid)


def workflow_update(data):
    existing = workflow_find_by_id(data.get('id'))
    if existing is None:
        raise NotFoundError('流程类型不存在')
    fields = ('name', 'icon')
    merged = dict(existing)
    for f in fields:
        if f in data:
            merged[f] = data[f]
    get_db().execute(
        'UPDATE tf_record_workflow SET name=?, icon=? WHERE id=?',
        (merged['name'], merged['icon'], existing['id']),
    )
    return workflow_find_by_id(existing['id'])


def workflow_delete(rid):
    cur = get_db().execute('DELETE FROM tf_record_workflow WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('流程类型不存在')


def workflow_find_all():
    return _all('SELECT * FROM tf_record_workflow ORDER BY created_at ASC')


def segment_find_by_id(rid):
    return _one('SELECT * FROM tf_record_workflow_segment WHERE id=?', (rid,))


def segment_create(data):
    cur = get_db().execute(
        'INSERT INTO tf_record_workflow_segment (workflow_id, name, sort_order, color) VALUES (?,?,?,?)',
        (
            data.get('workflow_id') or 0,
            data.get('name') or '',
            data.get('sort_order') or 0,
            data.get('color') or '#1890ff',
        ),
    )
    return segment_find_by_id(cur.lastrowid)


def segment_update(data):
    existing = segment_find_by_id(data.get('id'))
    if existing is None:
        raise NotFoundError('状态段不存在')
    fields = ('workflow_id', 'name', 'sort_order', 'color')
    merged = dict(existing)
    for f in fields:
        if f in data:
            merged[f] = data[f]
    get_db().execute(
        'UPDATE tf_record_workflow_segment SET workflow_id=?, name=?, sort_order=?, color=? WHERE id=?',
        (
            merged['workflow_id'],
            merged['name'],
            merged['sort_order'],
            merged['color'],
            existing['id'],
        ),
    )
    return segment_find_by_id(existing['id'])


def segment_delete(rid):
    cur = get_db().execute('DELETE FROM tf_record_workflow_segment WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('状态段不存在')


def segment_find_by_workflow(workflow_id):
    return _all(
        'SELECT * FROM tf_record_workflow_segment WHERE workflow_id=? ORDER BY sort_order ASC',
        (workflow_id,),
    )


def _segments_map(ids):
    ids = [i for i in ids if i]
    if not ids:
        return {}
    marks = ','.join('?' for _ in ids)
    return {r['id']: r for r in _all(f'SELECT * FROM tf_record_workflow_segment WHERE id IN ({marks})', ids)}


def record_find_by_id(rid):
    return _one('SELECT * FROM tf_record WHERE id=?', (rid,))


def record_create(data):
    cur = get_db().execute(
        'INSERT INTO tf_record (workflow_id, title, description, current_segment_id, is_archived) '
        'VALUES (?,?,?,?,0)',
        (
            data.get('workflow_id') or 0,
            data.get('title') or '',
            data.get('description') or None,
            data.get('current_segment_id') or 0,
        ),
    )
    return record_find_by_id(cur.lastrowid)


def record_update(data):
    existing = record_find_by_id(data.get('id'))
    if existing is None:
        raise NotFoundError('记录不存在')
    fields = ('workflow_id', 'title', 'description', 'current_segment_id', 'is_archived')
    merged = dict(existing)
    for f in fields:
        if f in data:
            merged[f] = data[f]
    get_db().execute(
        'UPDATE tf_record SET workflow_id=?, title=?, description=?, current_segment_id=?, is_archived=?, '
        'updated_at=CURRENT_TIMESTAMP WHERE id=?',
        (
            merged['workflow_id'],
            merged['title'],
            merged['description'],
            merged['current_segment_id'],
            merged['is_archived'],
            existing['id'],
        ),
    )
    return record_find_by_id(existing['id'])


def record_delete(rid):
    cur = get_db().execute('DELETE FROM tf_record WHERE id=?', (rid,))
    if cur.rowcount == 0:
        raise NotFoundError('记录不存在')


def record_find_all(workflow_id=None, is_archived=None):
    sql = 'SELECT * FROM tf_record'
    conds, vals = [], []
    if workflow_id is not None:
        conds.append('workflow_id=?')
        vals.append(workflow_id)
    if is_archived is not None:
        conds.append('is_archived=?')
        vals.append(is_archived)
    if conds:
        sql += ' WHERE ' + ' AND '.join(conds)
    sql += ' ORDER BY updated_at DESC'
    rows = _all(sql, vals)
    seg_map = _segments_map({r['current_segment_id'] for r in rows})
    for r in rows:
        r['current_segment'] = seg_map.get(r['current_segment_id'])
    return rows


def record_change_status(rid, to_segment_id, note=None):
    record = record_find_by_id(rid)
    if record is None:
        raise NotFoundError('记录不存在')
    segment = segment_find_by_id(to_segment_id)
    if segment is None:
        raise NotFoundError('目标状态段不存在')
    from_segment_id = record['current_segment_id'] or None
    get_db().execute(
        'INSERT INTO tf_record_log (record_id, from_segment_id, to_segment_id, note) VALUES (?,?,?,?)',
        (rid, from_segment_id, to_segment_id, note or None),
    )
    get_db().execute(
        'UPDATE tf_record SET current_segment_id=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
        (to_segment_id, rid),
    )
    saved = record_find_by_id(rid)
    saved['current_segment'] = segment
    return saved


def record_archive(rid):
    record = record_find_by_id(rid)
    if record is None:
        raise NotFoundError('记录不存在')
    get_db().execute('UPDATE tf_record SET is_archived=1, updated_at=CURRENT_TIMESTAMP WHERE id=?', (rid,))
    return record_find_by_id(rid)


def record_unarchive(rid):
    record = record_find_by_id(rid)
    if record is None:
        raise NotFoundError('记录不存在')
    get_db().execute('UPDATE tf_record SET is_archived=0, updated_at=CURRENT_TIMESTAMP WHERE id=?', (rid,))
    return record_find_by_id(rid)


def log_find_by_record(record_id):
    rows = _all(
        'SELECT * FROM tf_record_log WHERE record_id=? ORDER BY created_at DESC', (record_id,)
    )
    ids = set()
    for r in rows:
        if r['from_segment_id']:
            ids.add(r['from_segment_id'])
        ids.add(r['to_segment_id'])
    seg_map = _segments_map(ids)
    for r in rows:
        r['from_segment'] = seg_map.get(r['from_segment_id']) if r['from_segment_id'] else None
        r['to_segment'] = seg_map.get(r['to_segment_id'])
    return rows


def data_clear_all():
    for table in ('expense', 'account_balance', 'account', 'expense_category', 'asset'):
        get_db().execute(f'DELETE FROM {table}')
