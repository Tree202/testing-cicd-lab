import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from shop import calc_pay

VALID_TOKEN = "demo-user-token"


class ShopAPIHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        """静默测试日志，保持终端输出整洁"""
        return

    def _send_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        # 1. 路由检查：只开放 /api/checkout 接口
        if self.path != "/api/checkout":
            self._send_json(404, {"error": "接口路径不存在"})
            return

        # 2. 登录鉴权检查：未带合法令牌直接拦在门外（401）
        token = self.headers.get("Authorization")
        if token != VALID_TOKEN:
            self._send_json(401, {"error": "未登录或令牌无效"})
            return

        # 3. 解析前端传来的 JSON 参数，调用业务算价函数
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "JSON 格式错误"})
            return

        if "price" not in data:
            self._send_json(400, {"error": "缺少必填字段 price"})
            return

        try:
            paid = calc_pay(data["price"])
        except ValueError as err:
            self._send_json(400, {"error": str(err)})
            return

        # 4. 全部通过，返回 200 成功与实付金额
        self._send_json(200, {"status": "已支付", "paid": paid})


def create_server(port=0):
    """创建本地 HTTP 服务（port=0 会自动分配空闲端口）"""
    return HTTPServer(("127.0.0.1", port), ShopAPIHandler)
