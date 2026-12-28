import os
import socket
import time
import random

BASE = os.path.dirname(os.path.abspath(__file__))
FAULT = os.path.join(BASE, "fault.txt")  # 文件存在 = 故障模式

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("0.0.0.0", 9000))
s.listen(1)

print("模拟设备已启动 (9000)，等待网关...")

# 温度放在外层，重连时不会重新初始化
temp = 25.0

try:
    # 外层循环：不断等待新的网关连接
    while True:
        conn, addr = s.accept()
        print("网关已连接:", addr)

        try:
            # 内层循环：当前网关连接期间持续发送数据
            while True:
                # 有 fault.txt 就是 92℃，否则 25℃
                target = 92.0 if os.path.exists(FAULT) else 25.0

                # 温度逐渐靠近目标值，并加入噪声
                temp += (target - temp) * 0.08 + random.uniform(-0.2, 0.2)

                line = "TEMP=%.2f,HUMI=50,STATUS=RUN\n" % temp
                conn.sendall(line.encode())

                print("发送:", line.strip())
                time.sleep(2)

        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            print("网关断开了:", e)

        finally:
            # 只关闭当前客户端连接，不关闭服务器
            conn.close()
            print("等待网关重新连接...")

finally:
    s.close()
