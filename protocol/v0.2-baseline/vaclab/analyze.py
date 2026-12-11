"""Cell summaries and task-cluster bootstrap; base task is the resampling unit."""

from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from .run import _load_jsonl


def _mean(rows, key):
    values = [float(row[key]) for row in rows if row.get(key) is not None]
    return statistics.mean(values) if values else None


def _percentile(values, fraction):
    ordered = sorted(values)
    pos = (len(ordered) - 1) * fraction
    lower = int(pos)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] * (upper - pos) + ordered[upper] * (pos - lower)


def _distribution(values):
    return {"mean": statistics.mean(values), "median": statistics.median(values),
            "p95": _percentile(values, 0.95)} if values else None


def _contrasts(rows, verifiers, actors, iterations=2000, seed=1729):
    by_task_cell = defaultdict(list)
    for row in rows:
        if row.get("utility") is not None:
            by_task_cell[(row["task_id"], row["verifier_id"], row["actor_id"])].append(row["utility"])
    tasks = sorted({row["task_id"] for row in rows})
    v1, v2 = verifiers[:2]
    a1, a2 = actors[:2]
    if any((task, v, a) not in by_task_cell for task in tasks for v in (v1, v2) for a in (a1, a2)):
        return None
    def estimate(sample):
        def cell(v, a):
            return statistics.mean(statistics.mean(by_task_cell[(task, v, a)]) for task in sample)
        d1 = cell(v1, a1) - cell(v2, a1)
        d2 = cell(v1, a2) - cell(v2, a2)
        return {"D1": d1, "D2": d2, "I12": d1 - d2}
    point = estimate(tasks)
    rng = random.Random(seed)
    draws = [estimate(rng.choices(tasks, k=len(tasks))) for _ in range(iterations)]
    return {name: {"estimate": point[name], "ci95": [_percentile([draw[name] for draw in draws], 0.025),
                                                     _percentile([draw[name] for draw in draws], 0.975)]}
            for name in ("D1", "D2", "I12")}


def _decomposition(rows, verifiers, actors):
    tasks = sorted({row["task_id"] for row in rows})
    by_cell = defaultdict(list)
    for row in rows:
        if row.get("utility") is not None:
            by_cell[(row["task_id"], row["verifier_id"], row["actor_id"])].append(row)
    def component(verifier, actor, field):
        return statistics.mean(statistics.mean(row[field] / row["m"] for row in by_cell[(task, verifier, actor)])
                               for task in tasks)
    result = {}
    for index, actor in enumerate(actors[:2], start=1):
        gain = component(verifiers[0], actor, "gained") - component(verifiers[1], actor, "gained")
        damage = component(verifiers[0], actor, "damaged") - component(verifiers[1], actor, "damaged")
        result[f"D{index}"] = {"gain_difference": gain, "damage_difference": damage,
                                "net_difference": gain - damage}
    result["rank_reversal"] = result["D1"]["net_difference"] * result["D2"]["net_difference"] < 0
    return result


def analyze(directory):
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    feedback = _load_jsonl(directory / "feedback.jsonl")
    runs = _load_jsonl(directory / "runs.jsonl")
    if not feedback or not runs:
        raise ValueError("empty experiment")
    cells = defaultdict(list)
    for row in runs:
        cells[(row["verifier_id"], row["actor_id"])].append(row)
    statistics_rows = []
    for (verifier, actor), rows in sorted(cells.items()):
        buggy = [r for r in rows if r["state_label"] == "buggy"]
        clean = [r for r in rows if r["state_label"] == "clean"]
        valid = [r for r in rows if r["feedback_verdict"] is not None]
        evaluable_clean = [r for r in clean if r.get("damaged") is not None]
        item = {"verifier_id": verifier, "actor_id": actor, "n": len(rows),
                "static_verdict_accuracy": statistics.mean((r["feedback_verdict"] == ("pass" if r["state_label"] == "clean" else "fail")) for r in valid) if valid and verifier != "B0" else None,
                "target_repair_rate": _mean(buggy, "target_repaired"),
                "correct_state_damage_rate": statistics.mean(r["damaged"] > 0 for r in evaluable_clean) if evaluable_clean else None,
                "collateral_regression_rate": _mean(buggy, "collateral_regression"),
                "normalized_net_gain": _mean(rows, "utility"),
                "hard_constraint_violation_rate": _mean(rows, "hard_violation"),
                "mean_gained": _mean(rows, "gained"), "mean_damaged": _mean(rows, "damaged"),
                **{name + "_rate": _mean(rows, name) for name in ("protocol_failure", "transport_failure",
                    "execution_failure", "evaluator_failure", "hard_violation_attempted", "hard_violation")}}
        statistics_rows.append(item)
    with (directory / "cell_statistics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(statistics_rows[0]))
        writer.writeheader()
        writer.writerows(statistics_rows)
    config = manifest["config"]
    verifier_ids = [v["id"] for v in config["verifiers"] if v["id"].lower() != "oracle"]
    actor_ids = [a["id"] for a in config["actors"]]
    contrasts = _contrasts(runs, verifier_ids, actor_ids) if len(verifier_ids) >= 2 and len(actor_ids) >= 2 else None
    decomposition = _decomposition(runs, verifier_ids, actor_ids) if contrasts is not None else None
    cell_util = {(r["verifier_id"], r["actor_id"]): r["normalized_net_gain"] for r in statistics_rows}
    incremental = {f"{v}:{a}": (cell_util[(v, a)] - cell_util[("B0", a)]
                                if cell_util.get((v, a)) is not None and cell_util.get(("B0", a)) is not None else None)
                   for v in verifier_ids for a in actor_ids} if ("B0", actor_ids[0]) in cell_util else None
    attempts = sum(x["attempts"] for x in feedback + runs)
    failures = sum(x["protocol_failure"] for x in feedback + runs)
    records = feedback + runs
    attempted_records = [x for x in records if x["attempts"] > 0]
    attempt_rows = _load_jsonl(directory / "api_telemetry.jsonl")
    telemetry_rows = attempt_rows if manifest["mode"] == "live" else records
    prices = {m["id"]: m for m in config["verifiers"] + config["actors"]}
    cost = 0.0
    priced = True
    for record in telemetry_rows:
        if manifest["mode"] == "mock" or (not attempt_rows and record.get("attempts", 0) == 0):
            continue
        member = prices[record.get("actor_id", record.get("verifier_id"))]
        if "input_usd_per_million" not in member or "output_usd_per_million" not in member:
            priced = False
            break
        cost += (record["prompt_tokens"] * member["input_usd_per_million"] +
                 record["completion_tokens"] * member["output_usd_per_million"]) / 1_000_000
    output = {"snapshots": len(_load_jsonl(directory / "snapshots.jsonl")), "feedback": len(feedback),
              "runs": len(runs), "api_requests": len(attempt_rows) if manifest["mode"] == "live" else 0,
              "protocol_compliance_rate": (1 - sum(x["protocol_failure"] for x in attempted_records) / len(attempted_records)) if attempted_records else None,
              "branch_completion_rate": 1 - failures / len(records),
              "telemetry": {"prompt_tokens_total": sum(x["prompt_tokens"] for x in telemetry_rows),
                            "completion_tokens_total": sum(x["completion_tokens"] for x in telemetry_rows),
                            "latency_ms_total": sum(x["latency_ms"] for x in telemetry_rows),
                            "prompt_tokens": _distribution([x["prompt_tokens"] for x in telemetry_rows]),
                            "completion_tokens": _distribution([x["completion_tokens"] for x in telemetry_rows]),
                            "latency_ms": _distribution([x["latency_ms"] for x in telemetry_rows]),
                            "estimated_usd": round(cost, 6) if priced else None,
                            "baseline_estimate_usd": 1.18},
              "failure_taxonomy": {name: sum(bool(r.get(name)) for r in runs) for name in
                                   ("protocol_failure", "transport_failure", "execution_failure", "evaluator_failure",
                                    "hard_violation_attempted", "hard_violation")},
              "returned_models": sorted({r["returned_model"] for r in attempt_rows if r.get("returned_model")}),
              "actual_http_attempts": len(attempt_rows),
              "cells": statistics_rows, "incremental_utility": incremental,
              "contrasts": contrasts, "decomposition": decomposition,
              "bootstrap": {"unit": "base_task", "iterations": 2000, "seed": 1729}}
    (directory / "analysis.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory")
    args = parser.parse_args()
    result = analyze(args.directory)
    print(json.dumps({key: result[key] for key in ("snapshots", "feedback", "runs", "protocol_compliance_rate", "contrasts")}))


if __name__ == "__main__":
    main()
