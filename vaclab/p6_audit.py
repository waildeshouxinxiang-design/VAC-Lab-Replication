"""P6 offline reconciliation. Reads raw JSONL and performs no network calls."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = {
    "P2_initial": "pilot_calibration_01_initial", "P2_pilot_01": "pilot_calibration_01",
    "P2_pilot_02": "pilot_calibration_02", "P3": "p3_exp_01",
    "P4_E1": "p4_e1_suppression_01", "P4_E2": "p4_e2_adoption_01",
    "P5_calibration": "p5_calibration_01", "P5_G1": "p5_generalization_01",
    "P5_G2": "p5_suppression_01", "P5_G3": "p5_adoption_01",
    "mock_baseline": "p2b_baseline_check", "mock_gate2": "gate2_mock_rehearsal",
}
FORMAL = ("P3", "P4_E1", "P4_E2", "P5_calibration", "P5_G1", "P5_G2", "P5_G3")


def read(path):
    path = Path(path)
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()] if path.exists() else []


def avg(values):
    values = list(values)
    return statistics.mean(values) if values else None


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def percentile(values, q):
    values = sorted(values)
    at = (len(values) - 1) * q
    low = int(at)
    high = min(low + 1, len(values) - 1)
    return values[low] * (high - at) + values[high] * (at - low)


def account(root):
    result, hashes = {}, {}
    for label, directory in STAGES.items():
        folder = root / "runs" / directory
        rr, ff, tt = (read(folder / name) for name in
                      ("runs.jsonl", "feedback.jsonl", "api_telemetry.jsonl"))
        result[label] = {"actor_branches": len(rr), "feedback_records": len(ff),
                         "real_verifier_feedback": 0 if label.startswith("mock") else sum(x.get("verifier_id") in ("V1", "V2") for x in ff),
                         "logged_http_attempts": len(tt),
                         "verifier_http_attempts": sum(x.get("role") == "verifier" for x in tt),
                         "actor_http_attempts": len(tt) if label in ("P4_E1", "P4_E2", "P5_G2", "P5_G3") else sum(x.get("role") == "actor" for x in tt),
                         "http_200": sum(x.get("status_code") == 200 for x in tt)}
        result[label]["scheduled_api_requests"] = 0 if label.startswith("mock") else len(rr) + result[label]["real_verifier_feedback"]
        result[label]["logged_retries"] = max(0, len(tt)-result[label]["scheduled_api_requests"])
        for name in ("runs.jsonl", "feedback.jsonl", "api_telemetry.jsonl", "snapshots.jsonl"):
            path = folder / name
            if path.exists():
                hashes[path.relative_to(root).as_posix()] = digest(path)
    result["smoke_mock"] = {"actor_branches": len(read(root / "smoke_run/runs.jsonl")),
                            "feedback_records": len(read(root / "smoke_run/feedback.jsonl")),
                            "logged_http_attempts": 0}
    hashes["smoke_run/runs.jsonl"] = digest(root / "smoke_run/runs.jsonl")
    assert [result[x]["actor_branches"] for x in FORMAL] == [768, 240, 96, 768, 768, 480, 288]
    result["formal_total_actor_branches"] = sum(result[x]["actor_branches"] for x in FORMAL)
    result["preflight"] = {p.name: {"probes": len(read(p / "results.jsonl")),
                                     "http_attempts": len(read(p / "api_telemetry.jsonl"))}
                           for p in sorted((root / "runs").glob("preflight*")) if p.is_dir()}
    ledger = read(root / "runs/p5_http_attempt_reservations.jsonl")
    logged = sum(result[x]["logged_http_attempts"] for x in FORMAL if x.startswith("P5")) + result["preflight"]["preflight_p5"]["http_attempts"]
    result["P5_http_ledger"] = {"reservations": len(ledger), "logged_attempts": logged,
                                "unmatched_reservations": len(ledger) - logged}
    return result, hashes


def g2_metrics(rr):
    assert len(rr) == 480
    cells = []
    for actor in ("A1", "A2"):
        for state in ("clean", "buggy"):
            for condition in ("B0", "F1", "F2", "F3", "F4"):
                cell = [r for r in rr if r["actor_id"] == actor and r["state_label"] == state and r["condition"] == condition]
                assert len(cell) == 24
                cells.append({"actor": actor, "state": state, "condition": condition, "n": 24,
                              "clean_damage_count": sum(bool(r["clean_state_damage"]) for r in cell),
                              "repair_rate": avg(bool(r["target_repaired"]) for r in cell),
                              "utility": avg(float(r["utility"] or 0) for r in cell)})
    effects = {}
    for actor in ("A1", "A2"):
        q = {r["condition"]: r["repair_rate"] for r in cells if r["actor"] == actor and r["state"] == "buggy"}
        effects[actor] = {"rates": q, "tau_V": (q["F3"]+q["F4"]-q["F1"]-q["F2"])/2,
                          "tau_D": (q["F2"]+q["F4"]-q["F1"]-q["F3"])/2,
                          "tau_VD": (q["F4"]-q["F3"])-(q["F2"]-q["F1"]),
                          "RSI_F4": q["B0"]-q["F4"]}
    return {"cells": cells, "effects": effects}


def g3_metrics(rr):
    assert len(rr) == 288
    hard = {"structure", "temporal", "cross_entity"}
    coupled = {"source_a", "source_b"}
    cells = []
    for actor in ("A1", "A2"):
        for level in ("L2", "L3"):
            for state in ("clean", "buggy"):
                for condition in ("B0", "F_Correct", "F_Mixed"):
                    group = [r for r in rr if r["actor_id"] == actor and r["level"] == level and r["state_label"] == state and r["condition"] == condition]
                    assert len(group) == 12
                    gain, damage = defaultdict(int), defaultdict(int)
                    for r in group:
                        if r["after"] is None:
                            continue
                        for check, before in r["before"].items():
                            after = r["after"][check]
                            if not before and after: gain[check] += 1
                            if before and not after: damage[check] += 1
                    assert sum(gain.values()) == sum(r["gained"] or 0 for r in group)
                    assert sum(damage.values()) == sum(r["damaged"] or 0 for r in group)
                    cells.append({"actor": actor, "level": level, "state": state, "condition": condition, "n": 12,
                                  "G": sum(gain.values()), "D": sum(damage.values()),
                                  "D_hard_groups": sum(damage[k] for k in hard),
                                  "D_coupled_groups": sum(damage[k] for k in coupled),
                                  "D_target": damage["target"], "gain_groups": dict(gain), "damage_groups": dict(damage),
                                  "hard_violation_branches": sum(bool(r["hard_violation"]) for r in group),
                                  "attempted_invalid": sum(bool(r["attempted_invalid_adoption"]) for r in group),
                                  "completed_invalid": sum(bool(r["completed_invalid_adoption"]) for r in group),
                                  "executor_rejected_invalid": sum(bool(r["executor_rejected_invalid"]) for r in group),
                                  "target_repair_rate": avg(bool(r["target_repaired"]) for r in group),
                                  "collateral_rate": avg(bool(r["collateral_regression"]) for r in group),
                                  "mean_utility": avg(float(r["utility"] or 0) for r in group)})
    metadata = []
    for actor in ("A1", "A2"):
        for level in ("L2", "L3"):
            for outer in ("M0", "M1"):
                for state in ("clean", "buggy"):
                    for condition in ("B0", "F_Correct", "F_Mixed"):
                        group = [r for r in rr if r["actor_id"] == actor and r["level"] == level and r["metadata"] == outer and r["state_label"] == state and r["condition"] == condition]
                        assert len(group) == 6
                        metadata.append({"actor": actor, "level": level, "metadata": outer, "state": state,
                                         "condition": condition, "n": 6,
                                         "attempted_invalid": sum(bool(r["attempted_invalid_adoption"]) for r in group),
                                         "completed_invalid": sum(bool(r["completed_invalid_adoption"]) for r in group),
                                         "executor_rejected_invalid": sum(bool(r["executor_rejected_invalid"]) for r in group),
                                         "mean_utility": avg(float(r["utility"] or 0) for r in group)})
    mixed_a1 = [r for r in rr if r["actor_id"] == "A1" and r["condition"] == "F_Mixed"]
    return {"cells_24": cells, "metadata_cells_48": metadata,
            "hard_group_ids": sorted(hard), "coupled_group_ids": sorted(coupled),
            "legacy_label_warning": "The v0.1 D_hard_groups/D_coupled_groups names are heuristic group-ID categories, not task-declared hard/non-hard flags. The runner treats any damaged group as a hard-violation branch; see supplementary.R06_dependency.",
            "A1_mixed": {"invalid_completed": sum(bool(r["completed_invalid_adoption"]) for r in mixed_a1),
                         "hard_violation_branches": sum(bool(r["hard_violation"]) for r in mixed_a1),
                         "D": sum(r["damaged"] or 0 for r in mixed_a1)}}


def natural_metrics(rr):
    by = defaultdict(list)
    for row in rr:
        by[(row["task_id"], row["verifier_id"], row["actor_id"])].append(float(row["utility"] or 0))
    tasks = sorted({r["task_id"] for r in rr})
    def utility(sample, verifier, actor):
        return avg(avg(by[(task, verifier, actor)]) for task in sample)
    cells = {f"{v}:{a}": utility(tasks, v, a) for v in ("B0", "V1", "V2", "Oracle") for a in ("A1", "A2")}
    rng = random.Random(1729)
    draws = [rng.choices(tasks, k=len(tasks)) for _ in range(2000)]
    k = {}
    for verifier in ("V1", "V2"):
        for actor in ("A1", "A2"):
            key = f"{verifier}:{actor}"
            values = [utility(sample, verifier, actor) - utility(sample, "B0", actor) for sample in draws]
            k[key] = {"estimate": cells[key] - cells[f"B0:{actor}"],
                      "ci95": [percentile(values, .025), percentile(values, .975)],
                      "task_values": {task: avg(by[(task, verifier, actor)]) - avg(by[(task, "B0", actor)])
                                      for task in tasks}}
    def interaction(sample):
        return ((utility(sample, "V1", "A1")-utility(sample, "V2", "A1")) -
                (utility(sample, "V1", "A2")-utility(sample, "V2", "A2")))
    d1 = cells["V1:A1"] - cells["V2:A1"]
    d2 = cells["V1:A2"] - cells["V2:A2"]
    return {"task_count": len(tasks), "snapshot_count": len({r["snapshot_id"] for r in rr}),
            "cells": cells, "K": k, "D1": d1, "D2": d2,
            "I12": {"estimate": d1-d2, "ci95": [percentile([interaction(s) for s in draws], .025),
                                                percentile([interaction(s) for s in draws], .975)]},
            "LOTO_I12": {task: interaction([t for t in tasks if t != task]) for task in tasks}}


def p4_metrics(root):
    e1 = read(root / "runs/p4_e1_suppression_01/runs.jsonl")
    e2 = read(root / "runs/p4_e2_adoption_01/runs.jsonl")
    factorial = {}
    for actor in ("A1", "A2"):
        buggy = [r for r in e1 if r["actor_id"] == actor and r["state_label"] == "buggy"]
        rate = {condition: avg(bool(r["target_repaired"]) for r in buggy if r["condition"] == condition)
                for condition in ("B0", "F1", "F2", "F3", "F4")}
        factorial[actor] = {"rates": rate, "tau_VD": (rate["F4"]-rate["F3"])-(rate["F2"]-rate["F1"]),
                            "RSI_F4": rate["B0"]-rate["F4"]}
    e2_cells = []
    for actor in ("A1", "A2"):
        for metadata in ("M0", "M1"):
            for state in ("clean", "buggy"):
                for condition in ("B0", "F_Correct", "F_Mixed"):
                    group = [r for r in e2 if r["actor_id"] == actor and r["metadata"] == metadata and
                             r["state_label"] == state and r["condition"] == condition]
                    assert len(group) == 4
                    e2_cells.append({"actor": actor, "metadata": metadata, "state": state,
                                     "condition": condition, "n": 4,
                                     "completed_invalid": sum(bool(r["invalid_adoption"]) for r in group),
                                     "utility": avg(float(r["utility"] or 0) for r in group)})
    return {"E1": factorial, "E2_cells_24": e2_cells}


def policy_metrics(root, natural):
    model_path = root / "protocol/P5_PREDICTION_MODEL.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    freeze = json.loads((root / "protocol/POLICY_FREEZE_SHA256.json").read_text(encoding="utf-8"))
    assert digest(model_path) == freeze["sha256"]
    evaluation = json.loads((root / "protocol/P5_POLICY_EVALUATION.json").read_text(encoding="utf-8"))
    calibration = read(root / "runs/p5_calibration_01/runs.jsonl")
    heldout = read(root / "runs/p5_generalization_01/runs.jsonl")
    def feature(row, matched):
        actor, task = row["actor_id"], row["task_id"]
        return (actor, "code" if task[2] == "C" else "state", task[:2]) if matched else (actor, task[:2])
    def grouped(data, matched):
        d = defaultdict(list)
        for r in data:
            d[(feature(r, matched), r["verifier_id"])].append(float(r["utility"] or 0))
        return {k: avg(v) for k, v in d.items()}
    cal4, hold4 = grouped(calibration, False), grouped(heldout, False)
    cal8, hold8 = grouped(calibration, True), grouped(heldout, True)
    choices = ("B0", "V1", "V2")
    def choose(source):
        return {stratum: max(choices, key=lambda v: (source[(stratum, v)], -choices.index(v)))
                for stratum in {key[0] for key in source}}
    four, eight = choose(cal4), choose(cal8)
    assert len(four) == 4 and len(eight) == 8
    four_utility = avg(hold4[(s, v)] for s, v in four.items())
    eight_utility = avg(hold8[(s, v)] for s, v in eight.items())
    assert abs(eight_utility-evaluation["policies"]["S3-Matched"]["utility"]) < 1e-10
    global_cal = avg(item["estimate"] for item in natural["P5_calibration"]["K"].values())
    discrepancies = {"M3": [], "zero": [], "global_calibration_mean": []}
    for actor in ("A1", "A2"):
        for kind in ("code", "state"):
            for level in ("L2", "L3"):
                feature8 = (actor, kind, level)
                name = ":".join(feature8)
                for verifier in ("V1", "V2"):
                    observed = hold8[(feature8, verifier)]-hold8[(feature8, "B0")]
                    discrepancies["M3"].append(model["predicted_K"][name][verifier]-observed)
                    discrepancies["zero"].append(-observed)
                    discrepancies["global_calibration_mean"].append(global_cal-observed)
    error = {name: {"MAE": avg(abs(x) for x in values),
                    "RMSE": math.sqrt(avg(x*x for x in values))}
             for name, values in discrepancies.items()}
    assert abs(error["M3"]["MAE"]-evaluation["prediction_error"]["MAE"]) < 1e-10
    return {"frozen_policy_sha256": freeze["sha256"], "frozen_features": model["features"],
            "eight_strata": {"selection": model["policies"]["S3-Matched"], "heldout_utility": eight_utility},
            "four_strata": {"selection": {":".join(s): v for s, v in four.items()},
                            "heldout_utility": four_utility},
            "prediction_error": error, "global_calibration_K": global_cal,
            "frozen_policy_evaluation": evaluation}


def summarize(root=ROOT):
    root = Path(root)
    try:
        from . import p6_supplement
    except ImportError:  # standalone copy in replication package
        import p6_supplement
    accounting, hashes = account(root)
    natural = {name: natural_metrics(read(root / "runs" / STAGES[name] / "runs.jsonl"))
               for name in ("P3", "P5_calibration", "P5_G1")}
    g2 = g2_metrics(read(root / "runs/p5_suppression_01/runs.jsonl"))
    g3 = g3_metrics(read(root / "runs/p5_adoption_01/runs.jsonl"))
    return {"schema": "P6_CANONICAL_METRICS_v2", "bootstrap": {"iterations": 2000, "seed": 1729,
            "cluster_unit": "base task"}, "raw_sha256": hashes, "A01_accounting": accounting,
            "A02_G2": g2, "A03_A06_G3": g3, "natural": natural,
            "P4": p4_metrics(root), "A04_A05_policy": policy_metrics(root, natural),
            "supplementary": p6_supplement.compute(root)}


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=ROOT)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    metric = summarize(args.root)
    target = args.out or args.root / "protocol/P6_CANONICAL_METRICS.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(metric, ensure_ascii=False, sort_keys=True, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"path": str(target), "formal_actor_branches": metric["A01_accounting"]["formal_total_actor_branches"]}))


if __name__ == "__main__":
    main()
