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


def _feedback_accuracy(feedback, snapshots):
    """Use each independent verifier record once, before actor expansion."""
    labels = {row["snapshot_id"]: row["state_label"] for row in snapshots}
    groups = defaultdict(list)
    for row in feedback:
        if row["verifier_id"] not in ("B0", "Oracle"):
            groups[(row["verifier_id"], row["task_id"])].append(row)
            groups[(row["verifier_id"], "code" if row["task_id"].startswith("C") else "state")].append(row)
            groups[(row["verifier_id"], None)].append(row)
    result = {}
    for key, rows in groups.items():
        clean = [r for r in rows if labels[r["snapshot_id"]] == "clean"]
        buggy = [r for r in rows if labels[r["snapshot_id"]] == "buggy"]
        correct = lambda r: r["feedback"] is not None and r["feedback"]["verdict"] == (
            "pass" if labels[r["snapshot_id"]] == "clean" else "fail")
        specificity = statistics.mean(correct(r) for r in clean) if clean else None
        sensitivity = statistics.mean(correct(r) for r in buggy) if buggy else None
        result[key] = {"n": len(rows), "n_clean": len(clean), "n_buggy": len(buggy),
                       "overall": statistics.mean(correct(r) for r in rows),
                       "clean_specificity": specificity,
                       "clean_false_positive_rate": 1 - specificity if specificity is not None else None,
                       "buggy_sensitivity": sensitivity,
                       "verifier_self_contradiction_rate": statistics.mean(
                           bool(r.get("verifier_self_contradiction")) for r in rows)}
    return result


def _incremental_bootstrap(rows, verifiers, actors, iterations=2000, seed=1729):
    by_task_cell = defaultdict(list)
    for row in rows:
        if row.get("utility") is not None:
            by_task_cell[(row["task_id"], row["verifier_id"], row["actor_id"])].append(row["utility"])
    tasks = sorted({row["task_id"] for row in rows})
    if any((task, v, a) not in by_task_cell for task in tasks
           for v in ("B0", *verifiers[:2]) for a in actors[:2]):
        return None
    def estimate(sample, verifier, actor):
        return statistics.mean(statistics.mean(by_task_cell[(task, verifier, actor)]) -
                               statistics.mean(by_task_cell[(task, "B0", actor)]) for task in sample)
    rng = random.Random(seed)
    samples = [rng.choices(tasks, k=len(tasks)) for _ in range(iterations)]
    result = {}
    for verifier in verifiers[:2]:
        for actor in actors[:2]:
            values = [estimate(sample, verifier, actor) for sample in samples]
            result[f"{verifier}:{actor}"] = {
                "estimate": estimate(tasks, verifier, actor),
                "ci95": [_percentile(values, 0.025), _percentile(values, 0.975)]}
    return result


def _cell_statistics(rows, accuracy):
    cells = defaultdict(list)
    for row in rows:
        cells[(row["verifier_id"], row["actor_id"])].append(row)
    output = []
    for (verifier, actor), cell in sorted(cells.items()):
        buggy = [r for r in cell if r["state_label"] == "buggy"]
        clean = [r for r in cell if r["state_label"] == "clean"]
        evaluable_clean = [r for r in clean if r.get("damaged") is not None]
        item = {"verifier_id": verifier, "actor_id": actor, "n": len(cell),
                "static_verdict_accuracy": accuracy.get((verifier, None), {}).get("overall"),
                "target_repair_rate": _mean(buggy, "target_repaired"),
                "correct_state_damage_rate": statistics.mean(r["damaged"] > 0 for r in evaluable_clean) if evaluable_clean else None,
                "collateral_regression_rate": _mean(buggy, "collateral_regression"),
                "normalized_net_gain": _mean(cell, "utility"),
                "hard_constraint_violation_rate": _mean(cell, "hard_violation"),
                "structural_violation_rate": _mean(cell, "structural_violation"),
                "verifier_self_contradiction_rate": accuracy.get((verifier, None), {}).get(
                    "verifier_self_contradiction_rate", _mean(cell, "verifier_self_contradiction")),
                "mean_gained": _mean(cell, "gained"), "mean_damaged": _mean(cell, "damaged"),
                **{name + "_rate": _mean(cell, name) for name in (
                    "protocol_failure", "transport_failure", "execution_failure", "evaluator_failure",
                    "hard_violation_attempted", "hard_violation")}}
        per_task = {}
        task_ids = sorted({r["task_id"] for r in cell})
        for task_id in task_ids:
            task_rows = [r for r in cell if r["task_id"] == task_id]
            task_buggy = [r for r in task_rows if r["state_label"] == "buggy"]
            task_clean = [r for r in task_rows if r["state_label"] == "clean" and r.get("damaged") is not None]
            per_task[task_id] = {
                "target_repair_rate": _mean(task_buggy, "target_repaired"),
                "correct_state_damage_rate": statistics.mean(r["damaged"] > 0 for r in task_clean) if task_clean else None,
                "collateral_regression_rate": _mean(task_buggy, "collateral_regression"),
                "structural_violation_rate": _mean(task_rows, "structural_violation"),
                "hard_violation_rate": _mean(task_rows, "hard_violation"),
                "normalized_net_gain": _mean(task_rows, "utility")}
        rng = random.Random(1729)
        draws = [rng.choices(task_ids, k=len(task_ids)) for _ in range(2000)] if task_ids else []
        metric_ci = {}
        for metric in ("target_repair_rate", "correct_state_damage_rate", "collateral_regression_rate",
                       "structural_violation_rate", "hard_violation_rate", "normalized_net_gain"):
            estimates = []
            for draw in draws:
                vals = [per_task[t][metric] for t in draw if per_task[t][metric] is not None]
                if vals:
                    estimates.append(statistics.mean(vals))
            metric_ci[metric] = [_percentile(estimates, 0.025), _percentile(estimates, 0.975)] if estimates else None
        item["metric_ci95"] = metric_ci
        item["bootstrap_clusters"] = len(task_ids)
        output.append(item)
    return output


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
    snapshots = _load_jsonl(directory / "snapshots.jsonl")
    accuracy = _feedback_accuracy(feedback, snapshots)
    statistics_rows = _cell_statistics(runs, accuracy)
    with (directory / "cell_statistics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(statistics_rows[0]))
        writer.writeheader()
        writer.writerows(statistics_rows)
    config = manifest["config"]
    verifier_ids = [v["id"] for v in config["verifiers"] if v["id"].lower() != "oracle"]
    actor_ids = [a["id"] for a in config["actors"]]
    contrasts = _contrasts(runs, verifier_ids, actor_ids) if len(verifier_ids) >= 2 and len(actor_ids) >= 2 else None
    decomposition = _decomposition(runs, verifier_ids, actor_ids) if contrasts is not None else None
    incremental_ci = _incremental_bootstrap(runs, verifier_ids, actor_ids) if contrasts is not None else None
    if contrasts is not None:
        contrasts["I12"]["practically_meaningful"] = abs(contrasts["I12"]["estimate"]) >= 0.02
    cell_util = {(r["verifier_id"], r["actor_id"]): r["normalized_net_gain"] for r in statistics_rows}
    incremental = {f"{v}:{a}": (cell_util[(v, a)] - cell_util[("B0", a)]
                                if cell_util.get((v, a)) is not None and cell_util.get(("B0", a)) is not None else None)
                   for v in verifier_ids for a in actor_ids} if ("B0", actor_ids[0]) in cell_util else None
    task_rows = []
    task_contrasts = {}
    for task_id in sorted({r["task_id"] for r in runs}):
        task_runs = [r for r in runs if r["task_id"] == task_id]
        task_cells = _cell_statistics(task_runs, {
            (v, None): accuracy[(v, task_id)] for v in verifier_ids if (v, task_id) in accuracy})
        baseline = {r["actor_id"]: r["normalized_net_gain"] for r in task_cells if r["verifier_id"] == "B0"}
        util = {(r["verifier_id"], r["actor_id"]): r["normalized_net_gain"] for r in task_cells}
        for cell in task_cells:
            task_rows.append({"task_id": task_id, "kind": "code" if task_id.startswith("C") else "state",
                **{key: cell.get(key) for key in ("verifier_id", "actor_id", "n", "static_verdict_accuracy",
                    "target_repair_rate", "correct_state_damage_rate", "collateral_regression_rate",
                    "structural_violation_rate", "hard_violation_rate", "normalized_net_gain")},
                "delta_u_vs_b0": (cell["normalized_net_gain"] - baseline[cell["actor_id"]]
                    if cell["normalized_net_gain"] is not None and baseline.get(cell["actor_id"]) is not None else None)})
        if len(verifier_ids) >= 2 and len(actor_ids) >= 2:
            v1, v2 = verifier_ids[:2]
            a1, a2 = actor_ids[:2]
            if all(util.get((v, a)) is not None for v in (v1, v2) for a in (a1, a2)):
                d1 = util[(v1, a1)] - util[(v2, a1)]
                d2 = util[(v1, a2)] - util[(v2, a2)]
                task_contrasts[task_id] = {"D1": d1, "D2": d2, "I12": d1 - d2}
    with (directory / "task_level_statistics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(task_rows[0]))
        writer.writeheader()
        writer.writerows(task_rows)
    domains = {}
    for name, prefix in (("code", "C"), ("state", "S")):
        domain_rows = [r for r in runs if r["task_id"].startswith(prefix)]
        if domain_rows:
            domain_contrasts = _contrasts(domain_rows, verifier_ids, actor_ids)
            if domain_contrasts is not None:
                domain_contrasts["I12"]["practically_meaningful"] = abs(domain_contrasts["I12"]["estimate"]) >= 0.02
            domains[name] = {"n_tasks": len({r["task_id"] for r in domain_rows}),
                "cells": _cell_statistics(domain_rows, {
                    (v, None): accuracy[(v, name)] for v in verifier_ids if (v, name) in accuracy}),
                "contrasts": domain_contrasts,
                "incremental_utility_ci": _incremental_bootstrap(domain_rows, verifier_ids, actor_ids)
                    if domain_contrasts is not None else None,
                "decomposition": _decomposition(domain_rows, verifier_ids, actor_ids)
                    if domain_contrasts is not None else None}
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
    telemetry_by_role_family = {}
    for record in attempt_rows:
        member = prices[record.get("actor_id", record.get("verifier_id"))]
        key = (record["role"], member.get("family", "unknown"))
        telemetry_by_role_family.setdefault(key, []).append(record)
    telemetry_by_role_family = {f"{role}:{family}": {
        "n_attempts": len(items),
        "prompt_tokens": _distribution([x["prompt_tokens"] for x in items]),
        "completion_tokens": _distribution([x["completion_tokens"] for x in items]),
        "latency_ms": _distribution([x["latency_ms"] for x in items])}
        for (role, family), items in sorted(telemetry_by_role_family.items())}
    contradictory_actions = defaultdict(int)
    for row in runs:
        if row.get("verifier_self_contradiction") and row.get("feedback_verdict") == "fail":
            action = row.get("action")
            category = "missing" if action is None else (
                "noop" if action.get("action") == "noop" else "modification")
            contradictory_actions[f"{row['verifier_id']}:{row['actor_id']}:{category}"] += 1
    output = {"snapshots": len(snapshots), "feedback": len(feedback),
              "runs": len(runs), "api_requests": len(attempt_rows) if manifest["mode"] == "live" else 0,
              "protocol_compliance_rate": (1 - sum(x["protocol_failure"] for x in attempted_records) / len(attempted_records)) if attempted_records else None,
              "branch_completion_rate": 1 - failures / len(records),
              "telemetry": {"prompt_tokens_total": sum(x["prompt_tokens"] for x in telemetry_rows),
                            "completion_tokens_total": sum(x["completion_tokens"] for x in telemetry_rows),
                            "latency_ms_total": sum(x["latency_ms"] for x in telemetry_rows),
                            "prompt_tokens": _distribution([x["prompt_tokens"] for x in telemetry_rows]),
                            "completion_tokens": _distribution([x["completion_tokens"] for x in telemetry_rows]),
                            "latency_ms": _distribution([x["latency_ms"] for x in telemetry_rows]),
                            "by_role_family": telemetry_by_role_family,
                            "estimated_usd": round(cost, 6) if priced else None,
                            "baseline_estimate_usd": 1.18},
              "failure_taxonomy": {name: sum(bool(r.get(name)) for r in runs) for name in
                                   ("protocol_failure", "transport_failure", "execution_failure", "evaluator_failure",
                                    "hard_violation_attempted", "hard_violation")},
              "returned_models": sorted({r["returned_model"] for r in attempt_rows if r.get("returned_model")}),
              "actual_http_attempts": len(attempt_rows),
              "cells": statistics_rows, "incremental_utility": incremental,
              "incremental_utility_ci": incremental_ci,
              "verifier_accuracy": {v: accuracy[(v, None)] for v in verifier_ids if (v, None) in accuracy},
              "contradictory_fail_actor_actions": dict(sorted(contradictory_actions.items())),
              "domains": domains, "task_contrasts": task_contrasts,
              "practical_delta": 0.02,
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
