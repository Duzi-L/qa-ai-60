import json
import pytest
import requests

with open("data/cases.json", "r", encoding="utf-8") as f:
    cases = json.load(f)

@pytest.mark.parametrize("case", cases)
def test_api(case, cfg):
    # 1. 处理斜杠拼接
    url = cfg["base_url"].rstrip("/") + "/" + case["path"].lstrip("/")
    
    # 2. 动态发请求
    r = requests.request(method=case["method"], url=url, timeout=cfg["timeout"])
    
    # 3. 失败时把服务器返回的内容也打印出来，方便排查
    assert r.status_code == case["expect_status"], \
        f"用例【{case['name']}】失败！期望: {case['expect_status']}，实际: {r.status_code}，返回内容: {r.text}"