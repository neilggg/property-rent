#!/usr/bin/env python3
"""物业收租管理系统后端：SQLite 持久化 + REST API + 静态站点托管（仅依赖标准库）"""

import datetime
import json
import mimetypes
import os
import sqlite3
import sys
import time
import traceback
import uuid
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.environ.get('STATIC_DIR', os.path.join(BASE_DIR, 'static'))
DATA_DIR = os.environ.get('DATA_DIR', os.path.join(BASE_DIR, 'data'))
DB_PATH = os.path.join(DATA_DIR, 'property_rent.db')
PORT = int(os.environ.get('PORT', '80'))
MAX_BODY = 8 * 1024 * 1024

DEFAULT_SETTINGS = {
    'landlordName': '',
    'landlordPhone': '',
    'companyName': ''
}


class ApiError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def now_ms():
    return int(time.time() * 1000)


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def new_id():
    return uuid.uuid4().hex


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    conn.execute('PRAGMA busy_timeout = 10000')
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    with db() as conn:
        conn.execute('PRAGMA journal_mode = WAL')
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS properties (
                id TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS rent_records (
                id TEXT PRIMARY KEY,
                property_id TEXT NOT NULL,
                year INTEGER NOT NULL,
                month INTEGER NOT NULL,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(property_id, year, month),
                FOREIGN KEY(property_id) REFERENCES properties(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS tenant_history (
                id TEXT PRIMARY KEY,
                property_id TEXT NOT NULL,
                end_time INTEGER NOT NULL DEFAULT 0,
                payload TEXT NOT NULL,
                FOREIGN KEY(property_id) REFERENCES properties(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                payload TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_rent_records_property ON rent_records(property_id);
            CREATE INDEX IF NOT EXISTS idx_rent_records_year_month ON rent_records(year, month);
            CREATE INDEX IF NOT EXISTS idx_tenant_history_property ON tenant_history(property_id);
        ''')


def read_state(conn):
    properties = [json.loads(r['payload'])
                  for r in conn.execute('SELECT payload FROM properties ORDER BY rowid')]
    rent_records = [json.loads(r['payload'])
                    for r in conn.execute('SELECT payload FROM rent_records ORDER BY rowid')]
    tenant_history = [json.loads(r['payload'])
                      for r in conn.execute('SELECT payload FROM tenant_history ORDER BY end_time DESC, rowid DESC')]
    settings_row = conn.execute('SELECT payload FROM settings WHERE id = 1').fetchone()
    settings = json.loads(settings_row['payload']) if settings_row else dict(DEFAULT_SETTINGS)
    init_row = conn.execute("SELECT value FROM meta WHERE key = 'init_flag'").fetchone()
    return {
        'properties': properties,
        'rentRecords': rent_records,
        'tenantHistory': tenant_history,
        'settings': settings,
        'initialized': bool(init_row and init_row['value'] == '1')
    }


def set_meta(conn, key, value):
    conn.execute('INSERT INTO meta (key, value) VALUES (?, ?) '
                 'ON CONFLICT(key) DO UPDATE SET value = excluded.value', (key, str(value)))


def save_property(conn, incoming):
    if not isinstance(incoming, dict):
        raise ApiError('物业数据格式不正确')
    name = str(incoming.get('name') or '').strip()
    if not name:
        raise ApiError('请输入物业名称')
    try:
        monthly_rent = float(incoming.get('monthlyRent'))
    except (TypeError, ValueError):
        raise ApiError('请输入有效的月租金')
    if monthly_rent <= 0:
        raise ApiError('请输入有效的月租金')

    pid = incoming.get('id') or new_id()
    old_row = conn.execute('SELECT payload FROM properties WHERE id = ?', (pid,)).fetchone()
    if old_row:
        old = json.loads(old_row['payload'])
        tenant_fields = ('tenantName', 'tenantPhone', 'tenantIdCard')
        tenant_changed = any(
            f in incoming and incoming[f] != old.get(f) for f in tenant_fields
        )
        if tenant_changed and any(old.get(f) for f in tenant_fields):
            history = {
                'id': new_id(),
                'propertyId': pid,
                'tenantName': old.get('tenantName') or '',
                'tenantPhone': old.get('tenantPhone') or '',
                'tenantIdCard': old.get('tenantIdCard') or '',
                'leaseStart': old.get('leaseStart') or '',
                'leaseEnd': old.get('leaseEnd') or '',
                'endTime': now_ms()
            }
            conn.execute(
                'INSERT INTO tenant_history (id, property_id, end_time, payload) VALUES (?, ?, ?, ?)',
                (history['id'], pid, history['endTime'], json.dumps(history, ensure_ascii=False))
            )
        prop = {**old, **incoming, 'id': pid, 'name': name, 'monthlyRent': monthly_rent}
    else:
        prop = {**incoming, 'id': pid, 'name': name, 'monthlyRent': monthly_rent}
        if not prop.get('createTime'):
            prop['createTime'] = now_ms()

    conn.execute(
        'INSERT INTO properties (id, payload, updated_at) VALUES (?, ?, ?) '
        'ON CONFLICT(id) DO UPDATE SET payload = excluded.payload, updated_at = excluded.updated_at',
        (pid, json.dumps(prop, ensure_ascii=False), now_iso())
    )
    return prop


def save_rent_record(conn, incoming):
    if not isinstance(incoming, dict):
        raise ApiError('租金数据格式不正确')
    pid = str(incoming.get('propertyId') or '')
    if not pid:
        raise ApiError('缺少物业ID')
    if not conn.execute('SELECT 1 FROM properties WHERE id = ?', (pid,)).fetchone():
        raise ApiError('物业不存在')
    try:
        year = int(incoming.get('year'))
        month = int(incoming.get('month'))
    except (TypeError, ValueError):
        raise ApiError('年月不正确')

    rid = incoming.get('id')
    if rid:
        old_row = conn.execute('SELECT payload FROM rent_records WHERE id = ?', (rid,)).fetchone()
        if not old_row:
            raise ApiError('租金记录不存在', 404)
        old = json.loads(old_row['payload'])
        record = {**old, **incoming, 'id': rid, 'propertyId': pid, 'year': year, 'month': month}
    else:
        existing = conn.execute(
            'SELECT payload FROM rent_records WHERE property_id = ? AND year = ? AND month = ?',
            (pid, year, month)
        ).fetchone()
        if existing:
            old = json.loads(existing['payload'])
            rid = old['id']
            record = {**old, **incoming, 'id': rid, 'propertyId': pid, 'year': year, 'month': month}
        else:
            rid = new_id()
            record = {**incoming, 'id': rid, 'propertyId': pid, 'year': year, 'month': month}
            if not record.get('createTime'):
                record['createTime'] = now_ms()

    try:
        conn.execute(
            'INSERT INTO rent_records (id, property_id, year, month, payload, updated_at) '
            'VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET '
            'property_id = excluded.property_id, year = excluded.year, month = excluded.month, '
            'payload = excluded.payload, updated_at = excluded.updated_at',
            (rid, pid, year, month, json.dumps(record, ensure_ascii=False), now_iso())
        )
    except sqlite3.IntegrityError:
        raise ApiError('该物业该月已有租金记录，请刷新后重试')
    return record


def add_tenant_history(conn, pid, incoming):
    if not isinstance(incoming, dict):
        raise ApiError('历史租客数据格式不正确')
    if not conn.execute('SELECT 1 FROM properties WHERE id = ?', (pid,)).fetchone():
        raise ApiError('物业不存在', 404)
    history = {**incoming, 'id': new_id(), 'propertyId': pid, 'endTime': now_ms()}
    conn.execute(
        'INSERT INTO tenant_history (id, property_id, end_time, payload) VALUES (?, ?, ?, ?)',
        (history['id'], pid, history['endTime'], json.dumps(history, ensure_ascii=False))
    )
    return history


def bootstrap(conn):
    """仅首次初始化示例数据，之后幂等不重复写入"""
    flag = conn.execute("SELECT value FROM meta WHERE key = 'init_flag'").fetchone()
    if flag and flag['value'] == '1':
        return read_state(conn)

    now = datetime.datetime.now()
    year, month = now.year, now.month
    sample_properties = [
        {
            'id': new_id(),
            'name': '阳光花园3栋201室',
            'address': '深圳市南山区阳光花园3栋201室',
            'type': '出租屋',
            'tenantName': '张先生',
            'tenantPhone': '13800138001',
            'tenantIdCard': '440301199001011234',
            'monthlyRent': 4500,
            'deposit': 9000,
            'leaseStart': f'{year}-01-01',
            'leaseEnd': f'{year}-12-31',
            'notes': '押二付一',
            'createTime': now_ms()
        },
        {
            'id': new_id(),
            'name': '商业街12号商铺',
            'address': '深圳市福田区商业街12号',
            'type': '商铺',
            'tenantName': '李女士',
            'tenantPhone': '13800138002',
            'tenantIdCard': '440302198805056789',
            'monthlyRent': 12000,
            'deposit': 36000,
            'leaseStart': f'{year}-01-01',
            'leaseEnd': f'{year + 2}-12-31',
            'notes': '押三付一，含物业费',
            'createTime': now_ms()
        },
        {
            'id': new_id(),
            'name': '科技大厦15楼A单元',
            'address': '深圳市南山区科技园科技大厦15楼A',
            'type': '其他',
            'tenantName': '王总',
            'tenantPhone': '13800138003',
            'tenantIdCard': '440305199203034567',
            'monthlyRent': 8500,
            'deposit': 25500,
            'leaseStart': f'{year}-03-01',
            'leaseEnd': f'{year + 1}-02-28',
            'notes': '办公用',
            'createTime': now_ms()
        }
    ]
    for prop in sample_properties:
        save_property(conn, prop)

    today = now.strftime('%Y-%m-%d')
    sample_records = [
        {
            'propertyId': sample_properties[0]['id'],
            'year': year,
            'month': month,
            'baseRent': 4500,
            'electricityPrevReading': 1250,
            'electricityCurrReading': 1380,
            'electricityRate': 1.2,
            'electricityUsage': 130,
            'electricityFee': 156,
            'waterPrevReading': 320,
            'waterCurrReading': 335,
            'waterRate': 3.67,
            'waterUsage': 15,
            'waterFee': 55.05,
            'otherFee': 0,
            'expectedAmount': 4711.05,
            'paidAmount': 4711.05,
            'paidDate': today,
            'paymentMethod': '微信转账',
            'receiptNo': f'RCT{now.strftime("%Y%m%d%H%M%S")}01',
            'status': 'paid',
            'notes': '',
            'createTime': now_ms()
        },
        {
            'propertyId': sample_properties[1]['id'],
            'year': year,
            'month': month,
            'baseRent': 12000,
            'electricityPrevReading': 8900,
            'electricityCurrReading': 9250,
            'electricityRate': 1.2,
            'electricityUsage': 350,
            'electricityFee': 420,
            'waterPrevReading': 560,
            'waterCurrReading': 590,
            'waterRate': 3.67,
            'waterUsage': 30,
            'waterFee': 110.1,
            'otherFee': 200,
            'otherFeeItems': [{'name': '物业费', 'amount': 200}],
            'expectedAmount': 12730.1,
            'paidAmount': 12730.1,
            'paidDate': today,
            'paymentMethod': '银行转账',
            'receiptNo': f'RCT{now.strftime("%Y%m%d%H%M%S")}02',
            'status': 'paid',
            'notes': '本月租金已收到，含物业费200元',
            'createTime': now_ms()
        }
    ]
    for record in sample_records:
        save_rent_record(conn, record)

    set_meta(conn, 'init_flag', '1')
    return read_state(conn)


def export_all(conn):
    now = datetime.datetime.now()
    return {
        'version': '1.0',
        'app': 'property-rent-management',
        'backupTime': now.isoformat(),
        'data': {
            'properties': [json.loads(r['payload'])
                           for r in conn.execute('SELECT payload FROM properties ORDER BY rowid')],
            'rentRecords': [json.loads(r['payload'])
                            for r in conn.execute('SELECT payload FROM rent_records ORDER BY rowid')],
            'settings': (lambda row: json.loads(row['payload']) if row else dict(DEFAULT_SETTINGS))(
                conn.execute('SELECT payload FROM settings WHERE id = 1').fetchone()
            ),
            'tenantHistory': [json.loads(r['payload'])
                              for r in conn.execute('SELECT payload FROM tenant_history ORDER BY end_time DESC')]
        }
    }


def import_all(conn, backup):
    if not isinstance(backup, dict):
        raise ApiError('数据格式不正确')
    data = backup.get('data', backup)
    if not isinstance(data, dict) or not isinstance(data.get('properties'), list):
        raise ApiError('备份数据缺少物业信息')

    properties = data['properties']
    rent_records = data.get('rentRecords') or []
    tenant_history = data.get('tenantHistory') or []
    settings = data.get('settings') or dict(DEFAULT_SETTINGS)
    if not isinstance(rent_records, list) or not isinstance(tenant_history, list):
        raise ApiError('备份数据格式不正确')

    conn.execute('DELETE FROM rent_records')
    conn.execute('DELETE FROM tenant_history')
    conn.execute('DELETE FROM properties')
    conn.execute('DELETE FROM settings')

    for prop in properties:
        if not isinstance(prop, dict):
            raise ApiError('备份数据中的物业格式不正确')
        pid = prop.get('id') or new_id()
        prop = {**prop, 'id': pid}
        if not prop.get('createTime'):
            prop['createTime'] = now_ms()
        conn.execute(
            'INSERT INTO properties (id, payload, updated_at) VALUES (?, ?, ?)',
            (pid, json.dumps(prop, ensure_ascii=False), now_iso())
        )

    for record in rent_records:
        if not isinstance(record, dict):
            continue
        pid = str(record.get('propertyId') or '')
        if not conn.execute('SELECT 1 FROM properties WHERE id = ?', (pid,)).fetchone():
            continue
        rid = record.get('id') or new_id()
        try:
            year = int(record.get('year'))
            month = int(record.get('month'))
        except (TypeError, ValueError):
            continue
        record = {**record, 'id': rid}
        conn.execute(
            'INSERT INTO rent_records (id, property_id, year, month, payload, updated_at) '
            'VALUES (?, ?, ?, ?, ?, ?)',
            (rid, pid, year, month, json.dumps(record, ensure_ascii=False), now_iso())
        )

    for hist in tenant_history:
        if not isinstance(hist, dict):
            continue
        pid = str(hist.get('propertyId') or '')
        if not conn.execute('SELECT 1 FROM properties WHERE id = ?', (pid,)).fetchone():
            continue
        hid = hist.get('id') or new_id()
        try:
            end_time = int(hist.get('endTime') or 0)
        except (TypeError, ValueError):
            end_time = 0
        hist = {**hist, 'id': hid}
        conn.execute(
            'INSERT INTO tenant_history (id, property_id, end_time, payload) VALUES (?, ?, ?, ?)',
            (hid, pid, end_time, json.dumps(hist, ensure_ascii=False))
        )

    conn.execute(
        'INSERT INTO settings (id, payload) VALUES (1, ?) '
        'ON CONFLICT(id) DO UPDATE SET payload = excluded.payload',
        (json.dumps(settings, ensure_ascii=False),)
    )
    set_meta(conn, 'init_flag', '1')
    return {
        'success': True,
        'message': f'导入成功：{len(properties)}条物业，{len(rent_records)}条租金记录'
    }


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        sys.stderr.write('[%s] %s\n' % (self.log_date_time_string(), fmt % args))

    def do_GET(self):
        self._handle('GET')

    def do_POST(self):
        self._handle('POST')

    def do_PUT(self):
        self._handle('PUT')

    def do_DELETE(self):
        self._handle('DELETE')

    def _json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get('Content-Length') or 0)
        if length > MAX_BODY:
            raise ApiError('请求数据过大', 413)
        raw = self.rfile.read(length) if length else b'{}'
        try:
            return json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError('请求体不是合法JSON')

    def _handle(self, method):
        path = urlparse(self.path).path
        if not path.startswith('/api/'):
            if method == 'GET':
                self._serve_static(path)
            else:
                self._json(404, {'error': '接口不存在'})
            return

        try:
            self._api(method, path)
        except ApiError as err:
            self._json(err.status, {'error': err.message})
        except sqlite3.IntegrityError as err:
            self._json(400, {'error': f'数据冲突：{err}'})
        except Exception:
            traceback.print_exc()
            self._json(500, {'error': '服务器内部错误'})

    def _api(self, method, path):
        parts = [p for p in path.split('/') if p][1:]  # 去掉 'api'

        if method == 'GET' and parts == ['health']:
            return self._json(200, {'ok': True})

        if method == 'GET' and parts == ['state']:
            with db() as conn:
                return self._json(200, read_state(conn))

        if method == 'GET' and parts == ['export']:
            with db() as conn:
                return self._json(200, export_all(conn))

        if method == 'POST' and parts == ['bootstrap']:
            with db() as conn:
                return self._json(200, bootstrap(conn))

        if method == 'POST' and parts == ['import']:
            payload = self._read_json()
            with db() as conn:
                result = import_all(conn, payload)
            return self._json(200, result)

        if method == 'POST' and parts == ['properties']:
            payload = self._read_json()
            with db() as conn:
                prop = save_property(conn, payload)
            return self._json(200, {'property': prop})

        if method == 'DELETE' and len(parts) == 2 and parts[0] == 'properties':
            with db() as conn:
                cur = conn.execute('DELETE FROM properties WHERE id = ?', (parts[1],))
                if cur.rowcount == 0:
                    raise ApiError('物业不存在', 404)
            return self._json(200, {'success': True})

        if method == 'POST' and parts == ['rent-records']:
            payload = self._read_json()
            with db() as conn:
                record = save_rent_record(conn, payload)
            return self._json(200, {'record': record})

        if method == 'DELETE' and len(parts) == 2 and parts[0] == 'rent-records':
            with db() as conn:
                cur = conn.execute('DELETE FROM rent_records WHERE id = ?', (parts[1],))
                if cur.rowcount == 0:
                    raise ApiError('租金记录不存在', 404)
            return self._json(200, {'success': True})

        if method == 'POST' and len(parts) == 3 and parts[0] == 'properties' and parts[2] == 'tenant-history':
            payload = self._read_json()
            with db() as conn:
                history = add_tenant_history(conn, parts[1], payload)
            return self._json(200, {'history': history})

        if (method == 'DELETE' and len(parts) == 4 and parts[0] == 'properties'
                and parts[2] == 'tenant-history'):
            with db() as conn:
                cur = conn.execute(
                    'DELETE FROM tenant_history WHERE property_id = ? AND id = ?',
                    (parts[1], parts[3])
                )
                if cur.rowcount == 0:
                    raise ApiError('历史租客记录不存在', 404)
            return self._json(200, {'success': True})

        if method == 'PUT' and parts == ['settings']:
            payload = self._read_json()
            if not isinstance(payload, dict):
                raise ApiError('设置格式不正确')
            with db() as conn:
                conn.execute(
                    'INSERT INTO settings (id, payload) VALUES (1, ?) '
                    'ON CONFLICT(id) DO UPDATE SET payload = excluded.payload',
                    (json.dumps(payload, ensure_ascii=False),)
                )
            return self._json(200, {'settings': payload})

        raise ApiError('接口不存在', 404)

    def _serve_static(self, path):
        root = os.path.realpath(STATIC_DIR)
        if not os.path.isdir(root):
            return self._json(404, {'error': '前端资源未构建，请先执行 npm run build:h5'})

        rel = (path or '/').lstrip('/') or 'index.html'
        full = os.path.realpath(os.path.join(root, rel))
        if full != root and not full.startswith(root + os.sep):
            self.send_error(403)
            return
        if os.path.isdir(full):
            full = os.path.join(full, 'index.html')
        if not os.path.isfile(full):
            full = os.path.join(root, 'index.html')
        if not os.path.isfile(full):
            return self._json(404, {'error': 'index.html 不存在'})

        ctype = mimetypes.guess_type(full)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype in ('application/javascript', 'application/json'):
            ctype += '; charset=utf-8'
        with open(full, 'rb') as f:
            body = f.read()
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-cache' if full.endswith('index.html') else 'public, max-age=604800')
        self.end_headers()
        self.wfile.write(body)


def main():
    init_db()
    server = ThreadingHTTPServer(('0.0.0.0', PORT), Handler)
    print(f'property-rent server listening on :{PORT}, db={DB_PATH}, static={STATIC_DIR}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
