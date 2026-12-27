#!/usr/bin/env python3
"""后端 API 自动化测试（仅依赖标准库，覆盖鉴权、校验、并发、数据一致性与静态服务）"""

import concurrent.futures
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
TOKEN = 'test-secret-token-123'


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


class ApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='pr_api_test_')
        cls.port = free_port()
        cls.base = f'http://127.0.0.1:{cls.port}'
        env = dict(os.environ, PORT=str(cls.port), DATA_DIR=cls.tmp,
                   STATIC_DIR=os.path.abspath(os.path.join(BASE, '..', 'dist', 'build', 'h5')),
                   ACCESS_TOKEN=TOKEN)
        cls.proc = subprocess.Popen([sys.executable, os.path.join(BASE, 'app.py')],
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        for _ in range(80):
            try:
                st, _ = cls.request('GET', '/api/health')
                if st == 200:
                    return
            except Exception:
                time.sleep(0.05)
        raise RuntimeError('server failed to start: ' + cls.proc.stderr.read().decode('utf-8'))

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.proc.kill()

    @classmethod
    def request(cls, method, path, data=None, token=TOKEN, raw_body=None):
        body = raw_body if raw_body is not None else (
            json.dumps(data, ensure_ascii=False).encode('utf-8') if data is not None else None
        )
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['X-Access-Token'] = token
        req = urllib.request.Request(cls.base + path, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            with e:
                return e.code, json.loads(e.read().decode('utf-8'))

    def test_01_health_and_auth(self):
        st, body = self.request('GET', '/api/health', token=None)
        self.assertEqual(st, 200)
        self.assertTrue(body['ok'])
        for method, path in [('GET', '/api/state'), ('GET', '/api/export'),
                             ('POST', '/api/bootstrap'), ('POST', '/api/import'),
                             ('PUT', '/api/settings')]:
            st, _ = self.request(method, path, token=None)
            self.assertEqual(st, 401, f'{method} {path} must require auth')
        st, _ = self.request('POST', '/api/login', {'password': 'wrong'}, token=None)
        self.assertEqual(st, 401)
        st, body = self.request('POST', '/api/login', {'password': TOKEN}, token=None)
        self.assertEqual(st, 200)
        self.assertTrue(body['ok'])

    def test_02_bootstrap_idempotent_and_concurrent(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(lambda _: self.request('POST', '/api/bootstrap'), range(5)))
        self.assertTrue(all(st == 200 for st, _ in results))
        states = [body for _, body in results]
        self.assertTrue(all(len(s['properties']) == 3 for s in states))
        self.assertTrue(all(len(s['rentRecords']) == 2 for s in states))

    def test_03_validation_and_optimistic_lock(self):
        st, body = self.request('POST', '/api/properties', {'name': '', 'monthlyRent': 100})
        self.assertEqual(st, 400)
        st, _ = self.request('POST', '/api/properties', {'name': '测试', 'monthlyRent': -5})
        self.assertEqual(st, 400)
        st, _ = self.request('POST', '/api/properties', {'name': 'X' * 5000, 'monthlyRent': 100})
        self.assertEqual(st, 400)

        st, res = self.request('POST', '/api/properties', {
            'name': '测试物业', 'monthlyRent': 3000, 'tenantName': '旧租客', 'tenantPhone': '111'
        })
        self.assertEqual(st, 200)
        prop = res['property']
        pid = prop['id']

        # 模拟另一设备先改了物业
        st, updated = self.request('POST', '/api/properties', {**prop, 'name': '设备B修改'})
        self.assertEqual(st, 200)
        # 设备A用旧版本提交，应被拒绝（409）
        st, err = self.request('POST', '/api/properties', {**prop, 'name': '设备A修改'})
        self.assertEqual(st, 409, err)

        # 租客变更自动归档
        st, _ = self.request('POST', '/api/properties', {
            **updated['property'], 'tenantName': '新租客', 'tenantPhone': '222'
        })
        self.assertEqual(st, 200)
        st, state = self.request('GET', '/api/state')
        hist = [h for h in state['tenantHistory'] if h['propertyId'] == pid]
        self.assertEqual(len(hist), 1)
        self.assertEqual(hist[0]['tenantName'], '旧租客')
        ApiTestCase.pid = pid

    def test_04_rent_records_and_signature(self):
        st, res = self.request('POST', '/api/rent-records', {
            'propertyId': self.pid, 'year': 2026, 'month': 11,
            'baseRent': 3000, 'paidAmount': 3000, 'receiptNo': 'DUP001', 'status': 'paid'
        })
        self.assertEqual(st, 200)
        rec = res['record']
        self.assertEqual(rec['receiptNo'], 'DUP001')

        # 同物业同年月重复提交（无 id）视为更新，不新增记录
        st, res2 = self.request('POST', '/api/rent-records', {
            'propertyId': self.pid, 'year': 2026, 'month': 11, 'paidAmount': 3200
        })
        self.assertEqual(st, 200)
        self.assertEqual(res2['record']['id'], rec['id'])
        self.assertEqual(res2['record']['paidAmount'], 3200)

        # 旧版本覆盖应 409
        st, _ = self.request('POST', '/api/rent-records', {**rec, 'paidAmount': 9999})
        self.assertEqual(st, 409)

        # 另一个收据编号重复时后端重新生成唯一编号
        st, res3 = self.request('POST', '/api/rent-records', {
            'propertyId': self.pid, 'year': 2026, 'month': 12, 'receiptNo': 'DUP001'
        })
        self.assertEqual(st, 200)
        self.assertNotEqual(res3['record']['receiptNo'], 'DUP001')

        # 非法签名被拒绝，合法 PNG data URL 被接受
        st, _ = self.request('POST', '/api/rent-records', {
            **res3['record'], 'signature': 'javascript:alert(1)'
        })
        self.assertEqual(st, 400)
        st, _ = self.request('POST', '/api/rent-records', {
            **res3['record'], 'signature': 'data:image/png;base64,iVBORw0KGgo='
        })
        self.assertEqual(st, 200)
        ApiTestCase.rec_id = rec['id']

    def test_05_export_import_settings_cascade(self):
        st, exp = self.request('GET', '/api/export')
        self.assertEqual(st, 200)
        self.assertGreaterEqual(len(exp['data']['properties']), 4)

        st, _ = self.request('PUT', '/api/settings', {'landlordName': '房东甲'})
        self.assertEqual(st, 200)
        st, state = self.request('GET', '/api/state')
        self.assertEqual(state['settings']['landlordName'], '房东甲')

        st, res = self.request('POST', '/api/import', exp)
        self.assertEqual(st, 200)
        self.assertTrue(res['success'])
        st, state = self.request('GET', '/api/state')
        self.assertEqual(len(state['properties']), 4)

        st, _ = self.request('DELETE', f'/api/properties/{self.pid}')
        self.assertEqual(st, 200)
        st, state = self.request('GET', '/api/state')
        self.assertFalse(any(p['id'] == self.pid for p in state['properties']))
        self.assertFalse(any(r['propertyId'] == self.pid for r in state['rentRecords']))
        self.assertFalse(any(h['propertyId'] == self.pid for h in state['tenantHistory']))

    def test_06_static_and_traversal(self):
        req = urllib.request.Request(self.base + '/', headers={'X-Access-Token': TOKEN})
        with urllib.request.urlopen(req, timeout=5) as resp:
            html = resp.read().decode('utf-8')
            self.assertEqual(resp.status, 200)
            self.assertIn('物业收租管理', html)
            self.assertEqual(resp.headers.get('X-Content-Type-Options'), 'nosniff')
        st, _ = self.request('GET', '/api/../../server/app.py')
        self.assertIn(st, (404, 403))

    def test_07_login_rate_limit(self):
        codes = [self.request('POST', '/api/login', {'password': 'wrong'}, token=None)[0]
                 for _ in range(11)]
        self.assertEqual(codes[-1], 429)


if __name__ == '__main__':
    unittest.main()
