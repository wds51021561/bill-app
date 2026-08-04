import sqlite3
import threading
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / 'data' / 'database.db'

SCHEMA = '''
CREATE TABLE IF NOT EXISTS "expense" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "month_date" text NOT NULL, "date" text NOT NULL, "category" text NOT NULL, "name" text NOT NULL, "amount" real NOT NULL, "remark" text, "flag" text, "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP));
CREATE TABLE IF NOT EXISTS "account_balance" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "date" text NOT NULL, "account_name" text NOT NULL, "amount" real NOT NULL DEFAULT (0), "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP), CONSTRAINT "UQ_5f348532672508c5551410df94e" UNIQUE ("date", "account_name"));
CREATE TABLE IF NOT EXISTS "account" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "name" text NOT NULL, "sort_order" integer NOT NULL DEFAULT (0), "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP), CONSTRAINT "UQ_414d4052f22837655ff312168cb" UNIQUE ("name"));
CREATE TABLE IF NOT EXISTS "expense_category" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "name" text NOT NULL, "sort_order" integer NOT NULL DEFAULT (0), "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP), CONSTRAINT "UQ_33e79cfd65554d411354037e0bf" UNIQUE ("name"));
CREATE TABLE IF NOT EXISTS "asset" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "name" text NOT NULL, "category" text NOT NULL, "price" real NOT NULL, "status" text NOT NULL, "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP));
CREATE TABLE IF NOT EXISTS "tf_record_workflow" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "name" text NOT NULL, "icon" text NOT NULL DEFAULT (''), "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP), CONSTRAINT "UQ_c85f4ca8ad9399e0d41f3470714" UNIQUE ("name"));
CREATE TABLE IF NOT EXISTS "tf_record_workflow_segment" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "workflow_id" integer NOT NULL, "name" text NOT NULL, "sort_order" integer NOT NULL DEFAULT (0), "color" text NOT NULL DEFAULT ('#1890ff'), "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP));
CREATE TABLE IF NOT EXISTS "tf_record" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "workflow_id" integer NOT NULL, "title" text NOT NULL, "description" text, "current_segment_id" integer NOT NULL, "is_archived" integer NOT NULL DEFAULT (0), "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP), "updated_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP));
CREATE TABLE IF NOT EXISTS "tf_record_log" ("id" integer PRIMARY KEY AUTOINCREMENT NOT NULL, "record_id" integer NOT NULL, "from_segment_id" integer, "to_segment_id" integer NOT NULL, "note" text, "created_at" datetime NOT NULL DEFAULT (CURRENT_TIMESTAMP));
'''


class Database:
    def __init__(self, path=DB_PATH):
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute('PRAGMA foreign_keys = ON')
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def execute(self, sql, params=()):
        with self._lock:
            cur = self.conn.execute(sql, params)
            self.conn.commit()
            return cur

    def query(self, sql, params=()):
        with self._lock:
            return self.conn.execute(sql, params).fetchall()

    def query_one(self, sql, params=()):
        with self._lock:
            return self.conn.execute(sql, params).fetchone()

    def close(self):
        with self._lock:
            self.conn.close()


_db = None


def init_db(path=None):
    global _db
    if path is not None:
        if _db is not None:
            _db.close()
        _db = Database(path)
    elif _db is None:
        _db = Database()
    return _db


def get_db():
    if _db is None:
        raise RuntimeError('数据库未初始化，请先调用 init_db()')
    return _db
