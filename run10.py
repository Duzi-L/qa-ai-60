import subprocess          # 用来在python里调用系统命令（pytest）
import json                # 读resutl.json
import os                  # 建文件夹、判断文件是否存在
import shutil              # 复制文件（归档失败轮次的结果）
from datetime import datetime # 给归档文件加时间戳，避免重名

# 确保notes和reports/archive两个文件夹存在
os.makedirs("notes", exist_ok=True)
os.makedirs("reports/archive", exist_ok=True)

# 最终记录表写进这个notes/flaky.md文件里面
flaky_log = "notes/flaky.md"

# 用w模式打开，每次运行run10.py都会清空旧的记录，重新写
# 写的是Markdown表格的表头，后面每轮都往里面加一行
with open(flaky_log, "w", encoding="utf-8") as f:
    f.write("# 稳定性连跑记录\n\n")
    f.write("| 轮次 | 结果 | 通过 | 失败 | 错误 | 耗时(秒) |\n")
    f.write("|------|------|------|------|------|----------|\n")

for i in range(1, 11):
    print(f"\n========== 第 {i} 次运行 ==========")

    # 在python里面开一个子进程，执行python -m pytest tests/ -q
    proc = subprocess.run(
        ["python", "-m", "pytest", "tests/", "-q"],
        capture_output=True,   # 把pytest的输出捕获下来，不直接刷到当前终端，方便程序自己解析
        text=True,             # 把输出当字符串处理，而不是字节
        encoding="utf-8",
        errors="replace"       # 坏字符用替代符显示
    )

    # 解析最后一行汇总，比如 "5 passed in 1.23s" 或 "1 failed, 4 passed in 2.34s"
    for i in range(1, 11):
    print(f"\n========== 第 {i} 次运行 ==========")

    proc = subprocess.run(
        ["python", "-m", "pytest", "tests/", "-q"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )
   
   # 解析最后一行的内容
    lines = [line for line in (proc.stdout or "").splitlines() if line.strip()]
    last_line = lines[-1] if lines else ""
    
    # 以退出码判断是否通过
    all_passed = (proc.returncode == 0)
    
    # 打印最后一行内容
    print(f"第 {i} 次结果：{last_line or '无输出'}")

    # 读取 result.json 统计
    passed = failed = error = 0
    duration = 0
    if os.path.exists("reports/result.json"):
        with open("reports/result.json", encoding="utf-8") as rf:
            results = json.load(rf)
        passed = sum(1 for r in results if r["passed"])
        failed = sum(1 for r in results if not r["passed"])
        duration = round(sum(r["duration"] for r in results), 3)

        # 如果不稳定，单独归档这一轮的 result.json
        if not all_passed:
            archive_name = f"reports/archive/result_round{i}_{datetime.now().strftime('%H%M%S')}.json"
            shutil.copy("reports/result.json", archive_name)
            print(f"⚠️ 第 {i} 次出现失败，已归档到 {archive_name}")

    # 写入 flaky.md，“a”的意思是追加模式
    with open(flaky_log, "a", encoding="utf-8") as f:
        f.write(f"| {i} | {'PASS' if all_passed else 'FAIL'} | {passed} | {failed} | {error} | {duration} |\n")

    print(f"第 {i} 次结果：{last_line}")