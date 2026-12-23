import json
import threading
import unittest
from urllib import error, request
from api_server import VALID_TOKEN, create_server


class TestShopAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """测试开始前：在后台启动真实的微型 HTTP 后端服务"""
        cls.server = create_server(port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        """测试结束后：自动关闭后台服务，干净收尾"""
        cls.server.shutdown()
        cls.server.server_close()

    def post_json(self, path, payload, token=VALID_TOKEN):
        url = f"http://127.0.0.1:{self.port}{path}"
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if token is not None:
            headers["Authorization"] = token
        req = request.Request(url, data=data, headers=headers, method="POST")
        try:
            with request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_api_checkout_200_ok(self):
        """接口用例 1（正常下单）：带合法令牌且传 price=120，应返回 HTTP 200 与实付 100"""
        status, body = self.post_json("/api/checkout", {"price": 120})
        self.assertEqual(status, 200)
        self.assertEqual(body, {"status": "已支付", "paid": 100})

    def test_api_reject_401_unauthorized(self):
        """接口用例 2（安全鉴权）：不带登录令牌访问，必须返回 HTTP 401 拦在门外"""
        status, body = self.post_json("/api/checkout", {"price": 120}, token=None)
        self.assertEqual(status, 401)
        self.assertIn("未登录", body["error"])

    def test_api_reject_400_bad_field_and_negative(self):
        """接口用例 3（交接字段错 & 负数攻击）：字段写错成 amount 或传负数，必须返回 HTTP 400"""
        status1, body1 = self.post_json("/api/checkout", {"amount": 120})
        self.assertEqual(status1, 400)
        self.assertIn("缺少必填字段 price", body1["error"])

        status2, _ = self.post_json("/api/checkout", {"price": -50})
        self.assertEqual(status2, 400)

    def test_api_404_wrong_path(self):
        """接口用例 4（路径拼错）：请求不存在的网址路径，返回 HTTP 404"""
        status, _ = self.post_json("/api/pay_wrong", {"price": 120})
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
