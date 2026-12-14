"""用标准库复算《图解 GCode》第 5 章的两组历史实验。"""
from collections import Counter
import json
import math
from pathlib import Path
from statistics import mean, median


def passed(row):
    return row["delivered"] and row["judge_pass"] is True


def summarize(pairs):
    if not pairs or len({row["case"] for row in pairs}) != len(pairs):
        raise ValueError("需要非空且题号唯一的配对记录")
    for arm in ["A", "B"]:
        records = [row[arm] for row in pairs]
        times = sorted(r["elapsed_sec"] for r in records)
        print(f"\n{arm} 组，共 {len(records)} 次")
        print("终态", dict(Counter(r["workflow_stage"] for r in records)))
        print("已交付", sum(r["delivered"] for r in records))
        print("交付并通过", sum(map(passed, records)))
        print("未送去判卷", sum(r["judge_pass"] is None for r in records))
        print("提前交付", sum(r["early_delivery"] for r in records))
        print("漏预览测试", sum(r["omitted_test"] for r in records))
        print("漏预览评审", sum(r["omitted_review"] for r in records))
        print("平均用量", round(mean(r["tokens"] for r in records), 2))
        print("平均耗时", round(mean(times), 5))
        print("中位数", round(median(times), 5))
        print("P95（最近秩）", times[math.ceil(len(times)*0.95)-1])

    diff = []
    for pair in pairs:
        a, b = pair["A"], pair["B"]
        if passed(a) != passed(b):
            print("结果不同", pair["case"], "A 通过", passed(a), "B 通过", passed(b))
        if passed(a) and passed(b):
            diff.append(b["elapsed_sec"] - a["elapsed_sec"])
    print("共同通过", len(diff))
    if diff:
        print("共同通过时 B 更快", sum(t < 0 for t in diff))
        print("耗时差 B-A，均值", round(mean(diff), 4), "中位数", round(median(diff), 4))


if __name__ == "__main__":
    path = Path(__file__).with_name("paired.json")
    summarize(json.loads(path.read_text(encoding="utf-8")))
