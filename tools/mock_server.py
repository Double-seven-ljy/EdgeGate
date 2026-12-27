# 仅用于没有板子时预览前端（使用假数据）。真实运行请用板子上的 web.py + client.py。

import json
import random
import time
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

records = []

class MockHandler(SimpleHTTPRequestHandler):

    def do_GET(self):
        if urlparse(self.path).path == "/api/latest":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            self.wfile.write(
                json.dumps(records, ensure_ascii=False).encode("utf-8")
            )
        else:
            super().do_GET()


def generate_data():
    temperature = 25.0
    humidity = 55.0

    while True:
        temperature += random.uniform(-0.5, 0.5)
        humidity += random.uniform(-1.0, 1.0)

        temperature = max(18, min(35, temperature))
        humidity = max(30, min(85, humidity))

        status = "ALARM" if temperature > 32 else "RUN"

        records.append({
            "time": datetime.now().strftime("%H:%M:%S"),
            "temp": round(temperature, 2),
            "humi": round(humidity, 1),
            "status": status
        })

        if len(records) > 20:
            records.pop(0)

        time.sleep(2)


if __name__ == "__main__":
    import threading

    threading.Thread(target=generate_data, daemon=True).start()

    server = HTTPServer(("127.0.0.1", 8080), MockHandler)

    print("EdgeGate 模拟服务启动：http://127.0.0.1:8080")
    server.serve_forever()
