# EdgeGate — 基于 RK3576 的边缘数据网关

运行在 HZHY-AI200G（RK3576，Ubuntu 22.04）上的边缘数据采集与监控网关。

电脑端 `sim/server.py` 模拟现场设备，通过 TCP 发送温湿度数据；板子上的 `client.py` 接收、解析、做双阈值告警，并把数据写入 CSV；`web.py` 读取真实 CSV 数据，通过 HTTP/JSON 提供给浏览器前端展示。

## 功能

- 电脑端模拟设备：每 2 秒发送 `TEMP=xx,HUMI=xx,STATUS=RUN\n`
- 板子端 TCP 采集：按 `\n` 分帧，处理 TCP 粘包/半包
- 双阈值迟滞告警：≥80℃ 触发 ALARM，≤76℃ 恢复 RUN
- 本地存储：按天分文件，超过 1MB 自动轮转，每次写入后 flush
- Web 可视化：`/api/latest` 返回最近 20 条 JSON，前端每 2 秒轮询，Canvas 双曲线 + 表格
- 模拟故障：在 `sim/` 目录创建 `fault.txt`，温度逐渐升到 92℃

## 架构

```text
电脑 sim/server.py (TCP 9000，模拟设备)
        │ 每 2 秒发送 TEMP=25.30,HUMI=50,STATUS=RUN
        ▼
板子 client.py ──> storage.py ──> ~/edge/data/data_YYYYMMDD.csv
        │
        └── 告警判断：≥80℃ 触发 ALARM，≤76℃ 恢复 RUN

浏览器 ◄── HTTP :8080 ── web.py ◄── 读取 CSV 最近 20 条
```

## 目录结构

```text
board/
├── client.py                     # 板子端采集与告警
├── storage.py                    # CSV 存储与轮转
├── web.py                        # HTTP 服务 / JSON 接口
├── index_edgegate_dashboard.html # 前端仪表盘
├── sim/server.py                 # 电脑端模拟设备
├── tools/mock_server.py          # 可选：无板子时的前端预览（假数据）
├── docs/                         # 运行截图
├── README.md
└── .gitignore
```

## 运行

### 1. 电脑端（模拟设备）

```powershell
cd board
python sim\server.py
```

### 2. 板子端（两个终端）

```bash
cd ~/edge && python3 client.py
```

```bash
cd ~/edge && python3 web.py
```

### 3. 浏览器打开

```
http://192.168.1.159:8080/
```

模拟故障：在 `sim/` 目录创建 `fault.txt`，20–30 秒后温度升到 80℃ 以上，表格状态变为 `ALARM`；删除 `fault.txt` 后温度回落，低于 76℃ 恢复 `RUN`。

### 可选：没有板子时预览前端

```powershell
cd board
python tools\mock_server.py
```

浏览器打开 `http://127.0.0.1:8080/index_edgegate_dashboard.html`（使用随机假数据，仅用于前端预览）。

## 数据格式

- TCP 行协议：`TEMP=25.30,HUMI=50,STATUS=RUN\n`
- CSV 列：`time,temp,humi,status`
- HTTP 接口：`GET /api/latest` → JSON 数组（最近 20 条）

## 关键技术点

- **TCP 半包/粘包**：接收缓冲区按 `\n` 切分，半行留到下一次
- **双阈值迟滞**：`≥80℃` 触发 ALARM，`≤76℃` 才恢复，防止临界抖动刷屏
- **存储可靠性**：按天分文件 + 超过 1MB 轮转（改名 `.1`）+ 每次 `flush()`
- **多线程 HTTP**：`ThreadingHTTPServer`，避免浏览器多请求互相阻塞
- **纯标准库**：Python 无第三方依赖；前端原生 JS + Canvas

## 截图

![正常状态](docs/normal.png)

![告警状态](docs/alarm.png)

![CSV 记录](docs/csv.png)

## 已知限制 / 后续计划

- 设备数据目前由电脑端 `sim/server.py` 模拟（未接真实 RS485/Modbus 传感器）
- 客户端断线重连、systemd 开机自启尚未实现
- 后续计划：systemd 自启、断线重连、接入 Modbus RTU 传感器、NPU 推理（独立项目）
