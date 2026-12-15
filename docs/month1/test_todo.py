import pytest
from playwright.sync_api import sync_playwright, expect

# 这是一个前置准备（Fixture），每次测试前自动开浏览器，测试后自动关
@pytest.fixture(scope="function")
def page():
    with sync_playwright() as p:
        # 注意这里可以用 slow_mo 方便你肉眼看，实际工作中可以去掉
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context()
        page = context.new_page()
        
        # 把 page 对象交出去给测试函数用
        yield page 
        
        # 测试结束后执行清理
        context.close()
        browser.close()

# ================= 测试用例 1 =================
def test_add_one(page):
    page.goto("https://demo.playwright.dev/todomvc/#/")
    
    # 输入第一条待办
    page.get_by_role("textbox", name="What needs to be done?").fill("买牛奶")
    page.get_by_role("textbox", name="What needs to be done?").press("Enter")
    
    # 断言：买牛奶出现在页面上
    expect(page.get_by_text("买牛奶")).to_be_visible()

# ================= 测试用例 2 =================
def test_add_two(page):
    page.goto("https://demo.playwright.dev/todomvc/#/")
    
    # 输入第二条待办并勾选
    page.get_by_role("textbox", name="What needs to be done?").fill("写测试用例")
    page.get_by_role("textbox", name="What needs to be done?").press("Enter")
    
    # 勾选复选框
    page.get_by_role("checkbox", name="Toggle Todo").check()
    
    # 断言：复选框确实被勾上了
    expect(page.get_by_role("checkbox", name="Toggle Todo")).to_be_checked()

'''
import re 
from playwright.sync_api import Playwright, sync_playwright, expect
import pytest  # 改动 1：导入 pytest

@pytest.fixture # 改动 2：加一个前置准备，给 pytest 提供 playwright
def playwright():
    with sync_playwright() as p:
        yield p

def test_add_one(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False,slow_mo=1000)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://demo.playwright.dev/todomvc/")
    page.goto("https://demo.playwright.dev/todomvc/#/")
    page.get_by_role("textbox", name="What needs to be done?").fill("买牛奶")
    page.get_by_role("textbox", name="What needs to be done?").click()
    page.get_by_role("textbox", name="What needs to be done?").press("Enter")
    page.get_by_role("checkbox", name="Toggle Todo").check()
    expect(page.get_by_role("checkbox", name="Toggle Todo")).to_be_checked()
    context.close()
    browser.close()

def test_add_two(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False,slow_mo=1000)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://demo.playwright.dev/todomvc/")
    page.goto("https://demo.playwright.dev/todomvc/#/")
    page.get_by_role("textbox", name="What needs to be done?").fill("写测试用例")
    page.get_by_role("textbox", name="What needs to be done?").click()
    page.get_by_role("textbox", name="What needs to be done?").press("Enter")
    expect(page.get_by_text("写测试用例")).to_be_visible()
    context.close()
    browser.close()

# 改动 3：最底下的 with sync_playwright() 和 run(playwright) 直接删掉！
'''