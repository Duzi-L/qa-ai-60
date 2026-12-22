import json
import pytest
import os
import time
from playwright.sync_api import sync_playwright
from pages.todo_page import TodoPage # 从 pages/todo_page.py 导入页面类 TodoPage。
from utils.json_log import log_step

# 启动测试前一次性读入全部的UI用例，得到列表cases
with open("data/ui_cases.json", encoding="utf-8") as f:
    cases = json.load(f)
 
@pytest.mark.parametrize("case", cases, ids=[c["name"] for c in cases])    
# 定义一个 pytest 测试函数，函数名以 test_ 开头，pytest 会自动发现并执行。
def test_todo(case, run_id):
    print(f"当前用例 run_id: {run_id}")
    start = time.perf_counter()
    # failed用来记录这条记录是否失败
    failed = False
    # 启动Playwright引擎，P是入口对象。
    # with 保证块结束后自动清理底层资源，即使中间异常也会执行退出。
    with sync_playwright() as p:
        # 启动chrome浏览器，headless=False：显示浏览器窗口，方便肉眼观察。
        # 正式跑大批量用例时可去掉 slow_mo 并设 headless=True 提速
        #browser = p.chromium.launch(headless=False,slow_mo=500)
        #CI 上不需要肉眼看浏览器，headless=True 才能跑
        browser = p.chromium.launch(headless=True,slow_mo=0)

        
        # 创建独立浏览器上下文，类似无痕窗口，隔离Cookie/存储
        # trace必须开在context上，所以先建context，再开始trace
        context = browser.new_context()
        
        # 在context上开启trace:截图+DOM快照
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        
        # 在上下文里打开一个新标签页，返回 Page 对象。后续所有页面操作都通过这个 page 进行。
        page = context.new_page()
        
        # 创建 TodoPage 对象，把刚才的 page 传进去。
        # TodoPage.__init__ 会自动执行，把 page 和输入框、待办项、复选框定位器都准备好。
        # 之后测试脚本只用 todo.xxx()，不再出现 get_by_role、locator 这些定位代码。
        todo = TodoPage(page)
        
        try:
            # 调用页面类的open()
            todo.open()
            # 从用例字典取action，决定走哪个分支
            # get 表示如果字段缺失返回 None，不会直接报 KeyError。
            action = case.get("action")
            
            # 调用页面类的add()
            # 底层做三件事：在输入框填入文字 → 按 Enter 提交 → expect 断言文字在页面上可见
            if action == "add":
                before = todo.count()                
                todo.add(case["text"])
                # todo.count() 返回 .todo-list li 的个数。
                # 新增一条后，期望数量是 1；如果页面没有正确新增，这里会失败。
                # 这是测试脚本层自己写的断言，和页面类里的 expect 互补。
                assert todo.count() == before + 1
            elif action =="check":
                # 调用页面类 check_first()。
                # 底层：取第一个复选框 → .check() 勾选 → expect 断言已勾选。
                before = todo.count()
                todo.add(case["text"])
                assert todo.count() == before + 1
                todo.check_first()
                
            elif action == "delete":
                before = todo.count()
                todo.add(case["text"])
                assert todo.count() == before + 1
                todo.delete_first()
                assert todo.count() == before
                
                
            elif action == "empty":
                before = todo.count()
                todo.input_box.fill("")
                todo.input_box.press("Enter")
                assert todo.count() == before
            
            # 加一条预期失败的用例   
            elif action == "expect_fail":
                before = todo.count()
                todo.input_box.fill("")
                todo.input_box.press("Enter")
                with pytest.raises(AssertionError):
                    assert todo.count() == before + 1
                    
        # 任何异常都标记failed=Ture
        # raise 原样抛出，pytest 仍会判定用例失败，不会吞掉异常。
        except Exception:
            failed = True
            raise
        finally:
            ms = int((time.perf_counter() - start) * 1000)
            log_step(run_id, f"UI {case['name']}", "fail" if failed else "pass", ms)

            os.makedirs("reports", exist_ok=True)
            if failed:
                # 失败：把 trace 存成文件，文件名用用例名，并替换 / 防止路径非法。
                safe_name = case["name"].replace("/", "_")
                page.screenshot(path=f"reports/{run_id}-fail-{safe_name}.png")
                trace_path = f"reports/{run_id}-trace_{safe_name}.zip"
                print("将保存 trace 到:", trace_path)
                context.tracing.stop(path=trace_path)
                
            else:
                #成功：stop() 不带 path，trace 只在内存中结束，不落盘，避免生成一堆 zip。
                context.tracing.stop()
            context.close()
        
            # 关闭浏览器
            browser.close()
        
        