# 一、导入和初始化
import subprocess
import sys          # 用来控制程序退出码（sys.exit(0/1)）
import json         # 读json文件
import os           # 判断文件是否存在，切换工作目录
from datetime import datetime   # 记录开始结束时间
from utils.json_log import log_step
import time

# 取当前脚本所在目录，并强制把工作目录切过去，目的：无论从哪个目录执行 python run_all.py，都能正确找到 config.json、tests/、reports/。
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

_RUN_ID = time.strftime("%Y%m%d-%H%M%S")

# 先读公告配置文件
with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)
# 如果存在Local配置,就合并覆盖公共项
if os.path.exists("config.local.json"):
    with open("config.local.json","r",encoding="utf-8") as f:
        local_cfg = json.load(f)
    cfg.update(local_cfg)
# 取门禁阈值min_pass_rate，没有就用默认 0.9
min_pass_rate = cfg.get("min_pass_rate", 0.9)

# 记录开始时间，并打印分隔标题
start_time = datetime.now()
print(f"========== 开始运行：{start_time} ==========")

# 二、两个工具函数
# 把摘要写入run_summary.txt,"w"表示覆盖写，每次运行只保留最新的一次摘要
def write_summary(content):
    with open("run_summary.txt", "w", encoding="utf-8") as f:
        f.write(content)

# 统一失败处理，任一阶段失败都调用它
def fail(stage, reason):
    # 打印失败阶段和原因
    print(f"阶段失败：{stage}，原因：{reason}")
    # 写入run_summary.txt
    write_summary(
        f"失败阶段：{stage}\n"
        f"原因：{reason}\n"
        f"时间：{datetime.now()}\n"
    )
    # 让操作系统拿到非0退出码，CI/CD能识别失败
    sys.exit(1)

# 三、接口测试
# ========== 阶段 1：接口测试 ==========
print("\n========== 阶段 1：接口测试 ==========")
env_api = os.environ.copy()
env_api["RESULT_FILE"] = "reports/result_api.json"

start = time.perf_counter()
api_proc = subprocess.run(
    # 启动子进程执行 python -m pytest tests/test_api.py -q
    ["python", "-m", "pytest", "tests/test_api.py", "-q"],
    # 捕获输出，下面打印
    capture_output=True,
    # 防止乱码
    text=True,
    encoding="utf-8",
    errors="replace",
    env=env_api,
)
ms = int((time.perf_counter() - start) * 1000)
log_step(_RUN_ID, "接口测试", "pass" if api_proc.returncode == 0 else "fail", ms, kind="stage")
# 打印pytest输出到终端
print(api_proc.stdout)
if api_proc.stderr:
    print(api_proc.stderr)
    
# 接口测试失败（退出码非 0）立即 fail 退出。不会继续跑 UI 测试，这就是“接口先、UI 后，接口失败就停”。
if api_proc.returncode != 0:
    fail("阶段 1 接口测试", f"接口测试失败，退出码 {api_proc.returncode}")

# 四、UI测试,接口测试通过后,才跑UI测试
# ========== 阶段 2：UI 测试 ==========
print("\n========== 阶段 2：UI 测试 ==========")

env_ui = os.environ.copy()
env_ui["RESULT_FILE"] = "reports/result_ui.json"
start = time.perf_counter()

ui_proc = subprocess.run(
    ["python", "-m", "pytest", "tests/test_todo_pom.py", "-q"],
    # 捕获输出
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    env=env_ui,
)
ms = int((time.perf_counter() - start) * 1000)
log_step(_RUN_ID, "UI 测试", "pass" if ui_proc.returncode == 0 else "fail", ms, kind="stage")
# 打印pytest输出到终端
print(ui_proc.stdout)
if ui_proc.stderr:
    print(ui_proc.stderr)

# 失败即停
if ui_proc.returncode != 0:
    fail("阶段 2 UI 测试", f"UI 测试失败，退出码 {ui_proc.returncode}")

# 五、生成报告
# ========== 阶段 3：生成报告 ==========
print("\n========== 阶段 3：合并结果并生成报告 ==========")
# 检查 result.json 是否存在，不存在说明前面测试没产出结果，直接失败停止。
api_json = "reports/result_api.json"
ui_json = "reports/result_ui.json"

if not os.path.exists(api_json) or not os.path.exists(ui_json):
    fail("阶段 3 生成报告", "接口或 UI 结果文件不存在")
    
with open(api_json, encoding="utf-8") as f:
    api_results = json.load(f)
with open(ui_json, encoding="utf-8") as f:
    ui_results = json.load(f)

results = api_results + ui_results

# 合并写入统一的 result.json，供 report.py 使用
with open("reports/result.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4, ensure_ascii=False)
    
# 调用utils/report.py生成HTML报告
report_proc = subprocess.run(
    ["python", "utils/report.py"],
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
)

# 打印pytest输出到终端
print(report_proc.stdout)
if report_proc.stderr:
    print(report_proc.stderr)
    
# 报告脚本失败也会阻断。
if report_proc.returncode != 0:
    fail("阶段 3 生成报告", f"report.py 失败，退出码 {report_proc.returncode}")

# 六、质量门禁
# ========== 阶段 4：质量门禁 ==========
print("\n========== 阶段 4：质量门禁 ==========")

# 读结果
with open("reports/result.json", encoding="utf-8") as f:
    results = json.load(f)
    
# 按分别统计通过率。

api_pass = sum(1 for r in api_results if r["passed"])
ui_pass = sum(1 for r in ui_results if r["passed"])

# 计算总通过率，防止total=0时除0
total = len(results)
total_pass = sum(1 for r in results if r["passed"])
pass_rate = (total_pass / total) if total else 0

# 拼接可读性摘要
summary = (
    f"运行时间：{start_time} ~ {datetime.now()}\n"
    f"接口：{api_pass}/{len(api_results)}\n"
    f"UI：{ui_pass}/{len(ui_results)}\n"
    f"总计：{total_pass}/{total} ({pass_rate * 100:.1f}%)\n"
    f"pytest 退出码：接口 {api_proc.returncode} / UI {ui_proc.returncode}\n"
)

# 通过率低于阈值就拦截，写摘要，退出码 1。阈值来自 config.json，改配置不用改代码。
if pass_rate < min_pass_rate:
    print(f"质量门禁未通过：通过率 {pass_rate:.1%} < {min_pass_rate:.0%}")
    write_summary(
        summary
        + f"门禁结果：拦截（通过率 {pass_rate:.1%} < {min_pass_rate:.0%}）\n"
    )
    sys.exit(1)
    
# 通过则写摘要“通过”，打印完成，退出码 0。
write_summary(summary + "门禁结果：通过 \n")
print("全部完成")
sys.exit(0)