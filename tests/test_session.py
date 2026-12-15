# 去工具库（utils/api.py）里，把两个员工叫过来
from utils.api import get_with_retry, check

def test_api():
    # 让快递员去拿包裹（有网络重试保护）
    r = get_with_retry("/users/1")
    
    # 让质检员验货（如果结果不对，这里会报红）
    check(r, 200)