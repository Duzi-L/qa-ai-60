import json
import os
from collections import defaultdict


def load_records(path="run.jsonl"):
    if not os.path.exists(path):
        print(f"找不到日志文件：{path}")
        return []
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records

def average_by_step(records):
    step_ms = defaultdict(list)
    for r in records:
        step_ms[r["step"]].append(r["ms"])
    return {k: (sum(v) / len(v), len(v)) for k, v in step_ms.items()}

def analyze(path="run.jsonl"):
    records = load_records(path)
    if not records:
        return

    stages = [r for r in records if r.get("kind") == "stage"]
    cases = [r for r in records if r.get("kind") == "case"]

    print("========== 阶段耗时 ==========")
    stage_avg = average_by_step(stages)
    for step, (avg, count) in sorted(stage_avg.items(), key=lambda x: x[1][0], reverse=True):
        print(f"  {step}: 平均 {avg:.0f}ms，次数 {count}")

    print("\n========== 用例耗时 ==========")
    case_avg = average_by_step(cases)
    if case_avg:
        slowest = max(case_avg, key=lambda k: case_avg[k][0])
        avg, count = case_avg[slowest]
        print(f"最慢用例：{slowest}，平均 {avg:.0f}ms，次数 {count}")

        for step, (avg, count) in sorted(case_avg.items(), key=lambda x: x[1][0], reverse=True):
            print(f"  {step}: 平均 {avg:.0f}ms，次数 {count}")
    else:
        print("没有用例级日志（kind=case）")


if __name__ == "__main__":
    analyze("run.jsonl")