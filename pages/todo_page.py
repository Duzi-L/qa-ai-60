from playwright.sync_api import Page,expect

#定义一个页面类，代表页面
class TodoPage:
    # 构造函数，穿件对象时自动调用，page是外部传进来的浏览器页面对象
    def __init__(self,page):
        self.page = page
        # 定位输入待办的文本框
        self.input_box = page.get_by_role("textbox",name="What needs to be done?")
        # 一开始用CSS选择器定位所有待办项：todo-list下面的每个li
        # 后面用下面的替代  self.todo_items = page.locator(".todo-list li")
        self.todo_items = page.locator(".todo-list").get_by_role("listitem")
        # 定位页面上的复选框。TodoMVC 每条待办前都有一个 checkbox，所以这会匹配到多个。
        self.checkbox = page.get_by_role("checkbox")
        # 定位代办列表的删除按钮
        self.delete_button = page.get_by_role("button", name="Delete")

    '''
    # 打开页面，定义打开页面的动作，无参数
    def open(self):
        self.page.goto(
            "https://demo.playwright.dev/todomvc/#/",
            # 只等DOM解析完成，不等图片等全部资源，比默认的load更快，更不易超市
            wait_until="domcontentloaded",
            # 最多等下60s
            timeout=60000,
        )
    '''  
    # 打开本地网址
    def open(self):          # 👈 这里必须缩进 4 个空格，和 __init__ 对齐
        import os
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        html_path = os.path.join(base_dir, "demo.html")
        self.page.goto(
            f"file:///{html_path}",
            wait_until="domcontentloaded",
            timeout=30000,
        )
    
    # 定义“新增待办”的动作，text 是要输入的待办内容。
    # text: str 是类型提示，表示建议传字符串。
    def add(self,text:str):
        # 找到输入框，填写text，fill会清空原来的内容再输入
        self.input_box.fill(text)
        # 在输入框按回车，提交这条
        self.input_box.press("Enter")
        # 断言，页面上出现文字为text的元素，并且可见
        expect(self.page.get_by_text(text)).to_be_visible()
    
    # 定义统计当前待办数量的方法，->int表示返回整数
    def count(self)->int:
        # locator.count() 返回匹配到的元素个数。
        return self.todo_items.count()
    
    # 定义勾选第一条前复选框的动作
    def check_first(self):
        # self.checkbox 匹配了多个复选框，.first 取第一个
        self.checkbox.first.check()
        # 断言：第一个复选框处于已勾选的状态，若未勾选断言失败并报错
        expect(self.checkbox.first).to_be_checked()
        
    def delete_first(self):
        # 删除第一条待办（悬停后点删除按钮）
        before = self.count()          # 方法内部自己取
        item = self.todo_items.first
        item.hover()
        self.delete_button.first.click()
        expect(self.todo_items).to_have_count(before - 1)
    
        
    
        
        