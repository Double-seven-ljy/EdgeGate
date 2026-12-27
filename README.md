# EdgeGate — 基于 RK3576 的边缘数据网关

运行在 HZHY-AI200G（RK3576）上的边缘数据采集与监控网关：
采集模拟设备数据 → 解析与告警判断 → 本地 CSV 落盘 → 浏览器实时可视化。

## 架构
电脑 server.py (TCP 9000，模拟设备) │ 每 2 秒发 "TEMP=xx,HUMI=50,STATUS=RUN" ▼ 板子 client.py ──> storage.py ──> ~/edge/data/data_YYYYMMDD.csv │ 浏览器 ←── HTTP :8080 ←── web.py ←────────┘

代码块



- `client.py`：TCP 客户端，按 `\n` 分帧（处理粘包/半包），解析字段，80℃/76℃ 双阈值迟滞告警
- `storage.py`：按天分文件，超过 1MB 轮转，每次写入后 flush
- `web.py`：ThreadingHTTPServer，`/api/latest` 返回最近 20 条 JSON
- `index_edgegate_dashboard.html`：Canvas 双曲线 + 表格 + 连接状态，2 秒轮询
- `mock_server.py`：仅用于无板子时本地预览前端（127.0.0.1:8080，与 web.py 不同时运行）
- `server.py`：在电脑端运行的模拟设备（支持断线后重新等待连接）

## 运行

电脑端：
python C:\edge\sim\server.py

代码块



板子端（两个终端）：
cd ~/edge && python3 client.py cd ~/edge && python3 web.py

代码块



浏览器打开 `http://192.168.1.159:8080`。

模拟故障：在 `server.py` 同目录创建 `fault.txt`，温度会逐渐升到 92℃；
删除后回落到 25℃（约 20–30 秒）。

## 关键技术点

- **TCP 粘包处理**：接收缓冲区按 `\n` 切分，剩余半行保留到下次
- **双阈值迟滞**：≥80℃ 进入 ALARM，≤76℃ 才恢复，避免临界抖动刷屏
- **存储可靠性**：按天轮转 + 1MB 轮转 + flush，防止 eMMC 写满与断电丢数据
- **多线程 HTTP**：ThreadingHTTPServer 避免单线程阻塞导致浏览器 fetch 失败
- **前端**：原生 JS + Canvas，无第三方依赖

## 截图

![正常状态](docs/01-normal.png)
![告警状态](docs/02-alarm.png)
![CSV 记录](docs/03-csv.png)

## 后续计划

- systemd 开机自启与崩溃重启
- 客户端断线自动重连
- 接入真实 RS485/Modbus 传感器
- NPU 推理（独立项目）