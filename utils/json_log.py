import json
import time
import os

LOG_PATH = "run.jsonl"


def log_step(run_id: str, step: str, status: str, ms: int, kind: str = "case"):
    """
    写一条结构化日志到 run.jsonl，一行一个 JSON。
    kind: "stage" 阶段级 / "case" 用例级
    """
    record = {
        "run_id": run_id,
        "step": step,
        "status": status,
        "ms": ms,
        "kind": kind,
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")