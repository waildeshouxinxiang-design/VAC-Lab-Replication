"""P5 natural crossed analysis with dynamic group counts and task bootstrap."""
from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from .p5_run import _load_jsonl


def mean(rows, field):
    vals = [float(r[field]) if r.get(field) is not None else 0.0 for r in rows]
    return statistics.mean(vals) if vals else None


def percentile(values, p):
    values = sorted(values)
    at = (len(values) - 1) * p
    lo = int(at)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] * (hi - at) + values[hi] * (at - lo)


def analyze(directory, stage):
    directory = Path(directory)
    runs = _load_jsonl(directory / "runs.jsonl")
    feedback = _load_jsonl(directory / "feedback.jsonl")
    if len(runs) != 768 or len([r for r in feedback if r["verifier_id"] in ("V1", "V2")]) != 96:
        raise ValueError("P5 natural matrix incomplete")
    cells = defaultdict(list)
    task_cells = defaultdict(list)
    for row in runs:
        cells[(row["verifier_id"], row["actor_id"])].append(row)
        task_cells[(row["task_id"], row["verifier_id"], row["actor_id"])].append(row)
    def cell(rows):
        buggy = [r for r in rows if r["state_label"] == "buggy"]
        clean = [r for r in rows if r["state_label"] == "clean"]
        return {"n": len(rows), "utility": mean(rows, "utility"),
                "target_repair_rate": mean(buggy, "target_repaired"),
                "collateral_regression_rate": mean(buggy, "collateral_regression"),
                "clean_state_damage_rate": mean(clean, "hard_violation"),
                "hard_violation_rate": mean(rows, "hard_violation"),
                "protocol_failure_rate": mean(rows, "protocol_failure"),
                "transport_failure_rate": mean(rows, "transport_failure"),
                "execution_failure_rate": mean(rows, "execution_failure"),
                "prompt_tokens": sum(r.get("prompt_tokens", 0) for r in rows),
                "completion_tokens": sum(r.get("completion_tokens", 0) for r in rows),
                "latency_ms": sum(r.get("latency_ms", 0) for r in rows)}
    cell_stats = [{"verifier_id": v, "actor_id": a, **cell(rows)}
                  for (v, a), rows in sorted(cells.items())]
    with (directory / "cell_statistics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=cell_stats[0].keys())
        writer.writeheader()
        writer.writerows(cell_stats)
    task_stats = [{"task_id": task, "level": task[:2], "kind": "code" if task[2] == "C" else "state",
                   "verifier_id": v, "actor_id": a, **cell(rows)}
                  for (task, v, a), rows in sorted(task_cells.items())]
    with (directory / "task_level_statistics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=task_stats[0].keys())
        writer.writeheader()
        writer.writerows(task_stats)
    tasks = sorted({r["task_id"] for r in runs})
    def contrasts(sample):
        def util(verifier, actor):
            return statistics.mean(cell(task_cells[(task, verifier, actor)])["utility"] for task in sample)
        d1 = util("V1", "A1") - util("V2", "A1")
        d2 = util("V1", "A2") - util("V2", "A2")
        k = {f"{v}:{a}": util(v, a) - util("B0", a)
             for v in ("V1", "V2") for a in ("A1", "A2")}
        return {"D1": d1, "D2": d2, "I12": d1 - d2, "K": k}
    point = contrasts(tasks)
    rng = random.Random(1729)
    draws = [contrasts(rng.choices(tasks, k=len(tasks))) for _ in range(2000)]
    ci = {name: [percentile([r[name] for r in draws], 0.025),
                 percentile([r[name] for r in draws], 0.975)] for name in ("D1", "D2", "I12")}
    domains = {}
    for level in ("L2", "L3"):
        for kind in ("code", "state"):
            subset = [t for t in tasks if t.startswith(level) and (t[2] == "C") == (kind == "code")]
            domains[f"{level}:{kind}"] = {"n_tasks": len(subset), "contrasts": contrasts(subset),
                                          "b0_ceiling_rate": statistics.mean(
                                              cell(task_cells[(t, "B0", a)])["utility"] >=
                                              1 / (2 * (5 if level == "L2" else 6))
                                              for t in subset for a in ("A1", "A2"))}
    labels = {r["snapshot_id"]: r["state_label"] for r in _load_jsonl(directory / "snapshots.jsonl")}
    accuracy = {}
    for verifier in ("V1", "V2"):
        fr = [r for r in feedback if r["verifier_id"] == verifier]
        accuracy[verifier] = {
            "overall": statistics.mean(r["feedback"] is not None and r["feedback"]["verdict"] ==
                                       ("fail" if labels[r["snapshot_id"]] == "buggy" else "pass") for r in fr),
            "sensitivity": statistics.mean(r["feedback"] is not None and r["feedback"]["verdict"] == "fail"
                                           for r in fr if labels[r["snapshot_id"]] == "buggy"),
            "specificity": statistics.mean(r["feedback"] is not None and r["feedback"]["verdict"] == "pass"
                                           for r in fr if labels[r["snapshot_id"]] == "clean")}
    result = {"stage": stage, "tasks": len(tasks), "snapshots": len(labels),
              "verifier_feedback_records": len([r for r in feedback if r["verifier_id"] in ("V1", "V2")]),
              "actor_runs": len(runs), "cells": cell_stats, "contrasts": point,
              "contrast_ci95": ci, "domains": domains, "verifier_accuracy": accuracy,
              "bootstrap_iterations": 2000,
              "http_attempts": len(_load_jsonl(directory / "api_telemetry.jsonl"))}
    (directory / "analysis.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report_path = directory.parents[1] / "protocol" / ("P5_G1_EXPERIMENT_REPORT.md" if stage == "G1" else "P5_CALIBRATION_REPORT.md")
    report_path.write_text(
        f"# P5 {stage} natural crossed experiment\n\n"
        f"{len(tasks)} tasks, {len(labels)} snapshots, {result['verifier_feedback_records']} real verifier records, "
        f"{len(runs)} actor runs. D1={point['D1']:.4f}, D2={point['D2']:.4f}, I12={point['I12']:.4f}; "
        f"I12 task-bootstrap 95% CI [{ci['I12'][0]:.4f}, {ci['I12'][1]:.4f}]. "
        "Detailed cells, K values, domains, ceiling rates, costs and failures are in analysis.json.\n",
        encoding="utf-8")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory")
    p.add_argument("--stage", choices=("calibration", "G1"), required=True)
    args = p.parse_args()
    result = analyze(args.directory, args.stage)
    print(json.dumps({"stage": args.stage, "runs": result["actor_runs"]}))


if __name__ == "__main__":
    main()
