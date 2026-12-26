import os
import time

# 数据放在 ~/edge/data/ 下面
LOG_DIR = os.path.expanduser("~/edge/data")

# 单个文件最大 1MB，超了就换新的（嵌入式设备磁盘小，不能无限写）
MAX_BYTES = 1024 * 1024


def ensure_dir():
    """确保数据目录存在。相当于 C 里的 mkdir -p"""
    os.makedirs(LOG_DIR, exist_ok=True)
    #exist_ok=True 表示目录已经存在也不会报错。


def current_file():
    """算出'今天'的文件名，例如 ~/edge/data/data_20261126.csv"""
    day = time.strftime("%Y%m%d")                    # 得到 "20261126"
    return os.path.join(LOG_DIR, "data_" + day + ".csv")


def rotate_if_needed(path):
    """文件超过 1MB 就改名为 xxx.csv.1（旧的覆盖，只留一份）"""
    if os.path.exists(path) and os.path.getsize(path) > MAX_BYTES:
        os.replace(path, path + ".1")                # 原子改名


def append(line):
    """把一行写进 csv。line 的格式必须是：15:12:44,24.87,51,RUN"""
    path = current_file()
    rotate_if_needed(path)

    is_new = not os.path.exists(path)                # 文件不存在 = 新文件
    with open(path, "a", encoding="utf-8") as f:     # "a" = 追加模式
        if is_new:
            f.write("time,temp,humi,status\n")       # 新文件先写表头
        f.write(line + "\n")                         # 写数据，换行结尾
        f.flush()                                    # 立刻落盘，防断电丢数据

