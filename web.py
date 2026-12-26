import json
import os#引入数据包
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import storage #引入自己的代码，创建信息存储

BASE = os.path.dirname(os.path.abspath(__file__))# 页面文件路径
#PAGE = os.path.join(BASE, "index.html")# 本文件所在目录PAGE = os.path.join(BASE, "index.html")   
PAGE = os.path.join(BASE, "index_edgegate_dashboard.html")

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
            rows.append({"time": parts[0], "temp": float(parts[1]),
                         "humi": int(parts[2]), "status": parts[3]})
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