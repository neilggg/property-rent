#!/usr/bin/env python3
"""物业收租管理系统后端：鉴权 + SQLite 持久化 + REST API + 静态站点托管（仅依赖标准库）"""

import base64
import binascii
import datetime
import hmac
import json
import math
import mimetypes
import os
import secrets
import sqlite3
import sys
import threading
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
PORT = int(os.environ.get('PORT', '8080'))
MAX_BODY = 8 * 1024 * 1024
MAX_SIGNATURE = 3 * 1024 * 1024
MAX_ITEMS = 50

DEFAULT_SETTINGS = {
    'landlordName': '',
    'landlordPhone': '',
    'companyName': ''
}

TEXT_LIMITS = {
    'name': 200,
    'address': 500,
    'type': 50,
    'tenantName': 100,
    'tenantPhone': 50,
    'tenantIdCard': 50,
    'leaseStart': 30,
    'leaseEnd': 30,
    'notes': 2000,
    'paidDate': 30,
    'paymentMethod': 50,
    'receiptNo': 60,
    'receiptTenantName': 100,
    'receiptTenantPhone': 50,
    'receiptPropertyName': 200,
    'receiptPropertyAddress': 500,
    'landlordName': 100,
    'landlordPhone': 50,
    'companyName': 200
}

NUMBER_LIMITS = {
    'monthlyRent': (0.0001, 1e9),
    'deposit': (0, 1e9),
    'baseRent': (0, 1e9),
    'paidAmount': (0, 1e9),
    'expectedAmount': (0, 1e9),
    'otherFee': (0, 1e9),
    'electricityRate': (0, 1e4),
    'waterRate': (0, 1e4),
    'electricityPrevReading': (0, 1e9),
    'electricityCurrReading': (0, 1e9),
    'waterPrevReading': (0, 1e9),
    'waterCurrReading': (0, 1e9),
    'electricityUsage': (0, 1e9),
    'waterUsage': (0, 1e9),
    'electricityFee': (0, 1e9),
    'waterFee': (0, 1e9)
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


def new_receipt_no():
    now = datetime.datetime.now()
    return 'RCT' + now.strftime('%Y%m%d%H%M%S') + secrets.token_hex(2).upper()


def load_access_token():
    """优先使用环境变量 ACCESS_TOKEN；否则生成并持久化随机访问密码"""
    env_token = os.environ.get('ACCESS_TOKEN', '').strip()
    if env_token:
        return env_token, False
    token_file = os.path.join(DATA_DIR, 'access_token')
    if os.path.isfile(token_file):
        with open(token_file, 'r', encoding='utf-8') as f:
            token = f.read().strip()
        if token:
            return token, False
    token = secrets.token_urlsafe(18)
    with open(token_file, 'w', encoding='utf-8') as f:
        f.write(token)
    os.chmod(token_file, 0o600)
    return token, True


ACCESS_TOKEN, TOKEN_GENERATED = '', False
LOGIN_ATTEMPTS = {}
LOGIN_LOCK = threading.Lock()


def login_blocked(client_ip):
    """同一 IP 1 分钟内最多 10 次错误密码尝试，缓解暴力破解"""
    now = time.time()
    with LOGIN_LOCK:
        hits = [t for t in LOGIN_ATTEMPTS.get(client_ip, []) if now - t < 60]
        LOGIN_ATTEMPTS[client_ip] = hits
        return len(hits) >= 10


def record_login_failure(client_ip):
    with LOGIN_LOCK:
        LOGIN_ATTEMPTS.setdefault(client_ip, []).append(time.time())


def clear_login_failures(client_ip):
    with LOGIN_LOCK:
        LOGIN_ATTEMPTS.pop(client_ip, None)


def is_authorized(headers):
    provided = headers.get('X-Access-Token') or ''
    if not provided:
        auth = headers.get('Authorization') or ''
        if auth.startswith('Bearer '):
            provided = auth[7:].strip()
    return bool(provided) and hmac.compare_digest(provided, ACCESS_TOKEN)


@contextmanager
def db(immediate=False):
    conn = sqlite3.connect(DB_PATH, timeout=15, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    conn.execute('PRAGMA busy_timeout = 10000')
    try:
        conn.execute('BEGIN IMMEDIATE' if immediate else 'BEGIN DEFERRED')
        yield conn
        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except sqlite3.Error:
            pass
        raise
    finally:
        conn.close()


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    with db(immediate=True) as conn:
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
    try:
        os.chmod(DB_PATH, 0o600)
    except OSError:
        pass


# ========== 输入校验 ==========

def validate_value(key, value, depth=0):
    if depth > 5:
        raise ApiError('数据层级过深')
    if value is None:
        return
    if isinstance(value, bool):
        if key in NUMBER_LIMITS:
            raise ApiError(f'{key} 必须为数字')
        raise ApiError(f'{key} 格式不正确')
    if isinstance(value, (int, float)):
        if key in NUMBER_LIMITS:
            low, high = NUMBER_LIMITS[key]
            if not math.isfinite(value) or value < low or value > high:
                raise ApiError(f'{key} 超出有效范围')
        return
    if isinstance(value, str):
        if key == 'signature':
            if len(value) > MAX_SIGNATURE:
                raise ApiError('签名图片过大')
            if value:
                prefix = 'data:image/png;base64,'
                if not value.startswith(prefix):
                    raise ApiError('签名格式不正确，仅支持 PNG 图片')
                try:
                    base64.b64decode(value[len(prefix):], validate=True)
                except (binascii.Error, ValueError):
                    raise ApiError('签名图片数据损坏')
        else:
            limit = TEXT_LIMITS.get(key, 3000)
            if len(value) > limit:
                raise ApiError(f'{key} 内容过长（最多 {limit} 字符）')
        return
    if isinstance(value, list):
        if len(value) > MAX_ITEMS:
            raise ApiError(f'{key} 项目过多')
        for item in value:
            validate_value(key, item, depth + 1)
        return
    if isinstance(value, dict):
        if len(value) > MAX_ITEMS:
            raise ApiError(f'{key} 字段过多')
        for k, v in value.items():
            if not isinstance(k, str) or len(k) > 100:
                raise ApiError('字段名不合法')
            validate_value(k, v, depth + 1)
        return
    raise ApiError(f'{key} 类型不支持')


def validate_payload(payload):
    if not isinstance(payload, dict):
        raise ApiError('数据格式不正确')
    for key, value in payload.items():
        validate_value(key, value)
    if 'year' in payload and payload['year'] is not None:
        try:
            year = int(payload['year'])
        except (TypeError, ValueError):
            raise ApiError('年份不正确')
        if not (2000 <= year <= 2100):
            raise ApiError('年份超出有效范围')
    if 'month' in payload and payload['month'] is not None:
        try:
            month = int(payload['month'])
        except (TypeError, ValueError):
            raise ApiError('月份不正确')
        if not (1 <= month <= 12):
            raise ApiError('月份超出有效范围')


def check_version(incoming, old):
    """乐观锁：客户端携带 updatedAt 时，若与数据库版本不一致则拒绝覆盖"""
    client_v = incoming.get('updatedAt')
    old_v = old.get('updatedAt')
    if client_v is not None and old_v is not None and str(client_v) != str(old_v):
        raise ApiError('数据已被其他设备修改，请刷新后重试', 409)


# ========== 数据读写 ==========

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
    validate_payload(incoming)
    name = str(incoming.get('name') or '').strip()
    if not name:
        raise ApiError('请输入物业名称')
    try:
        monthly_rent = float(incoming.get('monthlyRent'))
    except (TypeError, ValueError):
        raise ApiError('请输入有效的月租金')
    if not (0.0001 <= monthly_rent <= 1e9):
        raise ApiError('请输入有效的月租金')

    pid = incoming.get('id') or new_id()
    if not isinstance(pid, str) or len(pid) > 100:
        raise ApiError('物业ID不合法')
    old_row = conn.execute('SELECT payload FROM properties WHERE id = ?', (pid,)).fetchone()
    if old_row:
        old = json.loads(old_row['payload'])
        check_version(incoming, old)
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
            validate_payload(history)
            conn.execute(
                'INSERT INTO tenant_history (id, property_id, end_time, payload) VALUES (?, ?, ?, ?)',
                (history['id'], pid, history['endTime'], json.dumps(history, ensure_ascii=False))
            )
        prop = {**old, **incoming, 'id': pid, 'name': name, 'monthlyRent': monthly_rent}
    else:
        prop = {**incoming, 'id': pid, 'name': name, 'monthlyRent': monthly_rent}
        if not prop.get('createTime'):
            prop['createTime'] = now_ms()
    prop['updatedAt'] = now_ms()

    conn.execute(
        'INSERT INTO properties (id, payload, updated_at) VALUES (?, ?, ?) '
        'ON CONFLICT(id) DO UPDATE SET payload = excluded.payload, updated_at = excluded.updated_at',
        (pid, json.dumps(prop, ensure_ascii=False), now_iso())
    )
    return prop


def save_rent_record(conn, incoming):
    validate_payload(incoming)
    pid = str(incoming.get('propertyId') or '')
    if not pid or len(pid) > 100:
        raise ApiError('缺少物业ID')
    if not conn.execute('SELECT 1 FROM properties WHERE id = ?', (pid,)).fetchone():
        raise ApiError('物业不存在')
    try:
        year, month = int(incoming.get('year')), int(incoming.get('month'))
    except (TypeError, ValueError):
        raise ApiError('年月不正确')
    if not (2000 <= year <= 2100 and 1 <= month <= 12):
        raise ApiError('年月超出有效范围')

    rid = incoming.get('id')
    if rid is not None and (not isinstance(rid, str) or len(rid) > 100):
        raise ApiError('记录ID不合法')
    if rid:
        old_row = conn.execute('SELECT payload FROM rent_records WHERE id = ?', (rid,)).fetchone()
        if not old_row:
            raise ApiError('租金记录不存在', 404)
        old = json.loads(old_row['payload'])
        check_version(incoming, old)
        record = {**old, **incoming, 'id': rid, 'propertyId': pid, 'year': year, 'month': month}
    else:
        existing = conn.execute(
            'SELECT payload FROM rent_records WHERE property_id = ? AND year = ? AND month = ?',
            (pid, year, month)
        ).fetchone()
        if existing:
            old = json.loads(existing['payload'])
            check_version(incoming, old)
            rid = old['id']
            record = {**old, **incoming, 'id': rid, 'propertyId': pid, 'year': year, 'month': month}
        else:
            rid = new_id()
            record = {**incoming, 'id': rid, 'propertyId': pid, 'year': year, 'month': month}
            if not record.get('createTime'):
                record['createTime'] = now_ms()

    # 保证收据编号唯一，避免多设备同时生成重复编号
    existing_nos = {
        json.loads(r[0]).get('receiptNo')
        for r in conn.execute('SELECT payload FROM rent_records WHERE id != ?', (rid,))
    }
    receipt_no = record.get('receiptNo')
    if not receipt_no or receipt_no in existing_nos:
        while True:
            receipt_no = new_receipt_no()
            if receipt_no not in existing_nos:
                break
    record['receiptNo'] = receipt_no
    record['updatedAt'] = now_ms()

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
    validate_payload(incoming)
    if not isinstance(pid, str) or len(pid) > 100:
        raise ApiError('物业ID不合法')
    if not conn.execute('SELECT 1 FROM properties WHERE id = ?', (pid,)).fetchone():
        raise ApiError('物业不存在', 404)
    history = {**incoming, 'id': new_id(), 'propertyId': pid, 'endTime': now_ms()}
    validate_payload(history)
    conn.execute(
        'INSERT INTO tenant_history (id, property_id, end_time, payload) VALUES (?, ?, ?, ?)',
        (history['id'], pid, history['endTime'], json.dumps(history, ensure_ascii=False))
    )
    return history


def bootstrap(conn):
    """仅首次初始化示例数据；BEGIN IMMEDIATE 保证并发请求不会重复写入"""
    flag = conn.execute("SELECT value FROM meta WHERE key = 'init_flag'").fetchone()
    if flag and flag['value'] == '1':
        return read_state(conn)

    now = datetime.datetime.now()
    year, month = now.year, now.month
    sample_properties = [
        {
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
            'notes': '押二付一'
        },
        {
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
            'notes': '押三付一，含物业费'
        },
        {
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
            'notes': '办公用'
        }
    ]
    created = [save_property(conn, prop) for prop in sample_properties]

    today = now.strftime('%Y-%m-%d')
    sample_records = [
        {
            'propertyId': created[0]['id'],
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
            'status': 'paid',
            'notes': ''
        },
        {
            'propertyId': created[1]['id'],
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
            'status': 'paid',
            'notes': '本月租金已收到，含物业费200元'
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
    if (not isinstance(rent_records, list) or not isinstance(tenant_history, list)
            or not isinstance(settings, dict)):
        raise ApiError('备份数据格式不正确')
    if len(properties) > 10000 or len(rent_records) > 100000 or len(tenant_history) > 100000:
        raise ApiError('备份数据量超出限制')
    for prop in properties:
        validate_payload(prop)
    for record in rent_records:
        if isinstance(record, dict):
            validate_payload(record)
    for hist in tenant_history:
        if isinstance(hist, dict):
            validate_payload(hist)
    validate_payload(settings)

    conn.execute('DELETE FROM rent_records')
    conn.execute('DELETE FROM tenant_history')
    conn.execute('DELETE FROM properties')
    conn.execute('DELETE FROM settings')

    for prop in properties:
        if not isinstance(prop, dict):
            raise ApiError('备份数据中的物业格式不正确')
        pid = prop.get('id') or new_id()
        if not isinstance(pid, str) or len(pid) > 100:
            raise ApiError('备份数据中的物业ID不合法')
        prop = {**prop, 'id': pid}
        if not prop.get('createTime'):
            prop['createTime'] = now_ms()
        if not prop.get('updatedAt'):
            prop['updatedAt'] = now_ms()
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
            year, month = int(record.get('year')), int(record.get('month'))
        except (TypeError, ValueError):
            continue
        if not (2000 <= year <= 2100 and 1 <= month <= 12):
            continue
        record = {**record, 'id': rid}
        if not record.get('updatedAt'):
            record['updatedAt'] = now_ms()
        if not record.get('receiptNo'):
            record['receiptNo'] = new_receipt_no()
        try:
            conn.execute(
                'INSERT INTO rent_records (id, property_id, year, month, payload, updated_at) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                (rid, pid, year, month, json.dumps(record, ensure_ascii=False), now_iso())
            )
        except sqlite3.IntegrityError:
            raise ApiError('备份数据中的租金记录存在重复')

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
    server_version = 'PropertyRent/1.0'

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

    def _send(self, status, body, ctype, extra_headers=None):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'no-referrer')
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def _json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self._send(status, body, 'application/json; charset=utf-8', {'Cache-Control': 'no-store'})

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
            parts = [p for p in path.split('/') if p][1:]
            if parts == ['health'] and method == 'GET':
                return self._json(200, {'ok': True})
            if parts == ['login'] and method == 'POST':
                ip = self.client_address[0]
                if login_blocked(ip):
                    return self._json(429, {'error': '尝试次数过多，请稍后再试'})
                payload = self._read_json()
                password = payload.get('password') if isinstance(payload, dict) else None
                if isinstance(password, str) and hmac.compare_digest(password, ACCESS_TOKEN):
                    clear_login_failures(ip)
                    return self._json(200, {'ok': True})
                record_login_failure(ip)
                return self._json(401, {'error': '访问密码错误'})

            if not is_authorized(self.headers):
                return self._json(401, {'error': '需要访问密码，请重新登录'})
            self._api(method, parts)
        except ApiError as err:
            self._json(err.status, {'error': err.message})
        except sqlite3.IntegrityError:
            self._json(409, {'error': '数据冲突，请刷新后重试'})
        except Exception:
            traceback.print_exc()
            self._json(500, {'error': '服务器内部错误'})

    def _api(self, method, parts):
        if method == 'GET' and parts == ['state']:
            with db() as conn:
                return self._json(200, read_state(conn))

        if method == 'GET' and parts == ['export']:
            with db() as conn:
                return self._json(200, export_all(conn))

        if method == 'POST' and parts == ['bootstrap']:
            with db(immediate=True) as conn:
                return self._json(200, bootstrap(conn))

        if method == 'POST' and parts == ['import']:
            payload = self._read_json()
            with db(immediate=True) as conn:
                result = import_all(conn, payload)
            return self._json(200, result)

        if method == 'POST' and parts == ['properties']:
            payload = self._read_json()
            with db(immediate=True) as conn:
                prop = save_property(conn, payload)
            return self._json(200, {'property': prop})

        if method == 'DELETE' and len(parts) == 2 and parts[0] == 'properties':
            with db(immediate=True) as conn:
                cur = conn.execute('DELETE FROM properties WHERE id = ?', (parts[1],))
                if cur.rowcount == 0:
                    raise ApiError('物业不存在', 404)
            return self._json(200, {'success': True})

        if method == 'POST' and parts == ['rent-records']:
            payload = self._read_json()
            with db(immediate=True) as conn:
                record = save_rent_record(conn, payload)
            return self._json(200, {'record': record})

        if method == 'DELETE' and len(parts) == 2 and parts[0] == 'rent-records':
            with db(immediate=True) as conn:
                cur = conn.execute('DELETE FROM rent_records WHERE id = ?', (parts[1],))
                if cur.rowcount == 0:
                    raise ApiError('租金记录不存在', 404)
            return self._json(200, {'success': True})

        if method == 'POST' and len(parts) == 3 and parts[0] == 'properties' and parts[2] == 'tenant-history':
            payload = self._read_json()
            with db(immediate=True) as conn:
                history = add_tenant_history(conn, parts[1], payload)
            return self._json(200, {'history': history})

        if (method == 'DELETE' and len(parts) == 4 and parts[0] == 'properties'
                and parts[2] == 'tenant-history'):
            with db(immediate=True) as conn:
                cur = conn.execute(
                    'DELETE FROM tenant_history WHERE property_id = ? AND id = ?',
                    (parts[1], parts[3])
                )
                if cur.rowcount == 0:
                    raise ApiError('历史租客记录不存在', 404)
            return self._json(200, {'success': True})

        if method == 'PUT' and parts == ['settings']:
            payload = self._read_json()
            validate_payload(payload)
            with db(immediate=True) as conn:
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
        self._send(200, body, ctype, {
            'Cache-Control': 'no-cache' if full.endswith('index.html') else 'public, max-age=604800'
        })


def main():
    global ACCESS_TOKEN, TOKEN_GENERATED
    os.umask(0o077)
    os.makedirs(DATA_DIR, exist_ok=True)
    ACCESS_TOKEN, TOKEN_GENERATED = load_access_token()
    init_db()
    server = ThreadingHTTPServer(('0.0.0.0', PORT), Handler)
    print(f'property-rent server listening on :{PORT}, db={DB_PATH}, static={STATIC_DIR}', flush=True)
    if TOKEN_GENERATED:
        print(f'首次启动已生成访问密码: {ACCESS_TOKEN}（保存于 {DATA_DIR}/access_token）', flush=True)
    else:
        print('访问密码已从 ACCESS_TOKEN 环境变量或数据目录加载', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
