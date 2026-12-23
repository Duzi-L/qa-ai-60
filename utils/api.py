import requests #发送HTTP请求
import json     #解析json配置文件和返回数据
import logging  #记录运行日志（替换print，把证据留存下来）
import time     #暂停程序，用于重试机制中的“等待”

# 这是一行故意改动的测试注释

#  配置日志系统
logging.basicConfig(
    filename="api.log",               # 日志写入当前目录的api.log文件
    level=logging.DEBUG,              # 记录级别：DEBUG及以上全部
    encoding="utf-8",                 # 千万别漏了这个，防止windows下中文乱码
    format="%(asctime)s %(levelname)s %(message)s",  #格式：时间 级别 内容
    force=True  # 👈 必须加上这个，强行覆盖其他地方的配置，确保这句生效
)
logging.info("===日志模块加载成功===")

#  正确读取公共全局配置（注意 open 和 f）
with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)
# 如果存在本地配置，替换取本地的配置
if os.path.exists("config.local.json"):
    with open("config.local.json", "r", encoding="utf-8") as f:
        cfg.update(json.load(f))
#  创建全局 Session
s = requests.Session()

#  定义 get 函数
def get_with_retry(path):
    # 优雅拼接URL
    url = cfg["base_url"].rstrip("/") + "/" + path.lstrip("/")

    # 3次重试
    for i in range(3):
        try:
            # 发起请求，使用全局Session，自动复用底层的TCP连接
            r = s.get(url, timeout=cfg["timeout"])
            
            # 只针对服务器端的严重错误（5xx）进行重试
            # 如果是 404、401 等业务错误，直接返回给外面的 check 去处理
            if r.status_code >= 500:
                raise requests.exceptions.HTTPError(f"服务器报错: {r.status_code}")
                
            # 一切正常，无论是 200 还是 404，只要不是 5xx，都算拿到了有效响应
            return r
        
        except (requests.exceptions.RequestException, requests.exceptions.HTTPError) as e:
            # 第 3 次还失败，记录失败原因，就彻底抛出异常
            if i == 2:
                logging.error(f"请求彻底失败，已重试 3 次。错误: {e}")
                raise e
            
            # 否则记录警告，等 1 秒后重试
            logging.warning(f"请求失败，第 {i+1} 次重试... 原因: {e}")
            time.sleep(1)

#  定义可复用断言
def check(r, expect):
    """检查请求的状态码是否符合预期"""
    assert r.status_code == expect, f"状态码 {r.status_code} 不是 {expect}"