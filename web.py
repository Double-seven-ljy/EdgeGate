import json
import os  # 路径与文件判断
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import storage  # 自己写的存储模块

BASE = os.path.dirname(os.path.abspath(__file__))   # 本文件所在目录
PAGE = os.path.join(BASE, "index_edgegate_dashboard.html")   # 前端页面（由 web.py 读取真实 CSV 数据）

#读CSV文件，返回最近n条数据
def read_last(n=20):
    path = storage.current_file()#找对应文件
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:#自动关闭文件
        lines = f.readlines()
    rows = []
    for line in lines[1:]:#跳过表头从第一个取到最后
        parts = line.strip().split(",")
        if len(parts) == 4:
            try:
                rows.append({"time": parts[0], "temp": float(parts[1]),
                             "humi": int(parts[2]), "status": parts[3]})
            except ValueError:
                continue
    return rows[-n:]#取到最后n个


class Handler(BaseHTTPRequestHandler): #类+继承
    def _send(self, body, ctype):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body) 

    def do_GET(self):
        if self.path == "/favicon.ico":#浏览器要的路径
            self.send_response(204)
            self.end_headers()
            return
        if self.path.startswith("/api/latest"):
            data = json.dumps(read_last(20), ensure_ascii=False).encode("utf-8")
            self._send(data, "application/json; charset=utf-8")
        else:
            with open(PAGE, "rb") as f:
                self._send(f.read(), "text/html; charset=utf-8")


ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
