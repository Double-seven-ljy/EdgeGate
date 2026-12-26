
import socket
import time
import storage

# 1. 连接电脑上的模拟传感器
c = socket.create_connection(("192.168.1.170", 9000), timeout=5)
c.settimeout(None)

print("已连接到模拟设备")

# 2. 创建数据目录
storage.ensure_dir()

# 3. 初始化接收缓冲区
buf = b""

# 4. 初始化告警状态
alarm = False

try:
    while True:
        data = c.recv(1024)

        if not data:
            print("设备断开")
            break

        buf += data

        # 只处理完整的一行
        while b"\n" in buf:
            raw, buf = buf.split(b"\n", 1)
            raw = raw.decode("utf-8").strip()

            if not raw:
                continue

            try:
                # 5. 解析设备数据
                parts = raw.split(",")

                if len(parts) != 3:
                    raise ValueError("数据格式不正确")

                temp = float(parts[0].split("=", 1)[1])
                humi = int(parts[1].split("=", 1)[1])

                # 6. 双阈值告警判断
                if temp >= 80:
                    alarm = True
                elif temp <= 76:
                    alarm = False

                # 7. 根据告警状态生成本地状态
                status = "ALARM" if alarm else "RUN"

                # 8. 生成时间戳
                ts = time.strftime("%H:%M:%S")

                print(
                    ts,
                    "| TEMP:", temp,
                    "| HUMI:", humi,
                    "| STATUS:", status
                )

                # 9. 写入 CSV
                line = "%s,%.2f,%d,%s" % (
                    ts, temp, humi, status
                )

                storage.append(line)

            except (ValueError, IndexError) as e:
                print("数据解析失败:", raw, e)
                continue

finally:
    c.close()
    print("TCP连接已关闭")
