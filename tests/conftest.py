import json
import time
import os
import pytest

# 用于收集用例运行结果的全局列表
test_results = []

'''
pytest.hookimpl(...)是一个装饰器。
pytest 在运行每个测试用例的特定阶段，都会自动去全局搜索有没有符合命名规则的函数。
pytest_runtest_makereport 就是官方钦定的名字，只要写了这个名字，pytest 每次生成测试报告时都会自动调用它。
'''
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # 这是一个 pytest 官方推荐的钩子写法，用于获取用例执行结果
    outcome = yield
    report = outcome.get_result()
    
    # 只在用例实际执行阶段收集，pytest跑一条用例一遍分三步（setup,call,teardown），如果不写，就会记录三次结果
    if report.when == "call":  
        # 判断是否通过（避免把 xfail(预期这条用例会失败) 算作失败）
        is_passed = report.passed or (report.skipped and hasattr(report, "wasxfail"))
        
        # 提取错误信息（如果有的话）
        error_msg = ""
        if report.failed:
            error_msg = str(report.longrepr)  # 获取详细的失败原因

        # 把结果存入列表
        test_results.append({
            "name": item.name,                       # 用例名称（比如 test_api[case0]）
            "passed": is_passed,                     # 是否通过 (True/False)
            "duration": round(report.duration, 3),   # 耗时（保留3位小数）
            "error": error_msg                       # 错误信息
        })

'''
整个测试会话结束后的钩子.
当所有的测试用例都跑完，整个测试会话（Session）即将结束时，
pytest 会调用这个函数。trylast=True 意味着等别人都处理完了，我最后来写数据。
'''
@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    # 确保 reports 文件夹存在，如果没有自动创建一个，如果已经存在，不要报错，直接跳过
    os.makedirs("reports", exist_ok=True)
    
    # 写入 JSON 文件
    # 打开（如果没有就新建）reports 目录下的 result.json 文件."w" 模式代表覆盖写入。
    with open("reports/result.json", "w", encoding="utf-8") as f:
        json.dump(test_results, f, indent=4, ensure_ascii=False)
    print(f"\n 测试结果已写入 reports/result.json，共 {len(test_results)} 条记录")
    
    
@pytest.fixture(scope="session")
def cfg():
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)