"""Freeze P5 calibration-only selection policies and score heldout deployment."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

from .p5_run import _load_jsonl


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "protocol"
CHOICES = ("B0", "V1", "V2")
ACTORS = ("A1", "A2")
STRATA = tuple((a, kind, level) for a in ACTORS for kind in ("code", "state") for level in ("L2", "L3"))


def _mean(rows, field, default=0.0):
    values = [float(r[field]) if r.get(field) is not None else 0.0 for r in rows]
    return statistics.mean(values) if values else default


def _kind(task_id):
    return "code" if task_id[2] == "C" else "state"


def _stratum(row):
    return (row["actor_id"], _kind(row["task_id"]), row["task_id"][:2])


def _key(a, kind, level):
    return f"{a}:{kind}:{level}"


def _choose(scores, candidates=CHOICES):
    return max(candidates, key=lambda v: (scores[v], -CHOICES.index(v)))


def freeze(calibration):
    calibration = Path(calibration)
    runs = _load_jsonl(calibration / "runs.jsonl")
    feedback = _load_jsonl(calibration / "feedback.jsonl")
    snapshots = _load_jsonl(calibration / "snapshots.jsonl")
    if len(runs) != 768 or len([r for r in feedback if r["verifier_id"] in ("V1", "V2")]) != 96:
        raise ValueError("calibration crossed matrix is incomplete")
    labels = {r["snapshot_id"]: r["state_label"] for r in snapshots}
    feedback_by_key = {(r["snapshot_id"], r["verifier_id"], r["rep_id"]): r for r in feedback}
    def empirical(rows, verifier, actor=None, kind=None, level=None):
        subset = [r for r in rows if r["verifier_id"] == verifier and
                  (actor is None or r["actor_id"] == actor) and
                  (kind is None or _kind(r["task_id"]) == kind) and
                  (level is None or r["task_id"].startswith(level))]
        return _mean(subset, "utility")
    accuracy = {}
    for verifier in ("V1", "V2"):
        fr = [r for r in feedback if r["verifier_id"] == verifier]
        accuracy[verifier] = statistics.mean(
            r["feedback"] is not None and r["feedback"]["verdict"] == ("fail" if labels[r["snapshot_id"]] == "buggy" else "pass")
            for r in fr)
    s1 = _choose(accuracy, ("V1", "V2"))
    s2 = _choose({v: empirical(runs, v) for v in CHOICES})
    policy = {name: {} for name in ("S0", "S1", "S2", "S3", "S3-Matched", "S4")}
    params = {}
    predictions = {}
    for actor, kind, level in STRATA:
        name = _key(actor, kind, level)
        stratum_rows = [r for r in runs if _stratum(r) == (actor, kind, level)]
        m = 5 if level == "L2" else 6
        q0 = _mean([r for r in stratum_rows if r["verifier_id"] == "B0" and r["state_label"] == "buggy"],
                   "target_repaired")
        base_damage = _mean([r for r in stratum_rows if r["verifier_id"] == "B0"], "damaged")
        actor_scores = {v: empirical(runs, v, actor=actor) for v in CHOICES}
        matched_scores = {v: empirical(runs, v, actor=actor, kind=kind, level=level) for v in CHOICES}
        predicted = {"B0": 0.0}
        parameter_cell = {"q0": q0, "baseline_damage": base_damage, "m": m}
        for verifier in ("V1", "V2"):
            local_feedback = [r for r in feedback if r["verifier_id"] == verifier and
                              _kind(r["task_id"]) == kind and r["task_id"].startswith(level) and
                              labels[r["snapshot_id"]] == "buggy"]
            sensitivity = statistics.mean(r["feedback"] is not None and r["feedback"]["verdict"] == "fail"
                                          for r in local_feedback)
            buggy = [r for r in stratum_rows if r["verifier_id"] == verifier and r["state_label"] == "buggy"]
            true_rows = [r for r in buggy if r["feedback_verdict"] == "fail"]
            false_rows = [r for r in buggy if r["feedback_verdict"] != "fail"]
            r_t = _mean(true_rows, "target_repaired")
            if false_rows:
                r_f = _mean(false_rows, "target_repaired")
                fallback = None
            else:
                pooled = [r for r in runs if r["verifier_id"] == verifier and r["actor_id"] == actor and
                          r["state_label"] == "buggy" and r["feedback_verdict"] != "fail"]
                r_f = _mean(pooled, "target_repaired")
                fallback = "actor_pooled_false_negative" if pooled else "zero_unobserved"
            delta_l = _mean([r for r in stratum_rows if r["verifier_id"] == verifier], "damaged") - base_damage
            predicted[verifier] = (0.5 * (sensitivity * r_t + (1 - sensitivity) * r_f - q0) - delta_l) / m
            parameter_cell[verifier] = {"s": sensitivity, "r_T": r_t, "r_F": r_f,
                                        "r_F_fallback": fallback, "delta_L": delta_l,
                                        "n_feedback_buggy": len(local_feedback), "n_actor_buggy": len(buggy)}
        predictions[name] = predicted
        params[name] = parameter_cell
        policy["S0"][name] = "B0"
        policy["S1"][name] = s1
        policy["S2"][name] = s2
        policy["S3"][name] = _choose(actor_scores)
        policy["S3-Matched"][name] = _choose(matched_scores)
        policy["S4"][name] = _choose(predicted)
    model = {"action_space": list(CHOICES), "tie_breaking": list(CHOICES),
             "features": ["actor", "kind", "level"], "known_buggy_prevalence": 0.5,
             "calibration_run_hashes": {name: hashlib.sha256((calibration / name).read_bytes()).hexdigest()
                                        for name in ("manifest.json", "feedback.jsonl", "runs.jsonl")},
             "verifier_static_accuracy": accuracy, "parameters": params,
             "predicted_K": predictions, "policies": policy}
    model_path = PROTOCOL / "P5_PREDICTION_MODEL.json"
    hash_path = PROTOCOL / "POLICY_FREEZE_SHA256.json"
    if model_path.exists() or hash_path.exists():
        raise FileExistsError("P5 policy already frozen")
    model_path.write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    hash_path.write_text(json.dumps({"file": model_path.name,
                                     "sha256": hashlib.sha256(model_path.read_bytes()).hexdigest()}, indent=2) + "\n",
                         encoding="utf-8")
    (PROTOCOL / "P5_CALIBRATION_REPORT.md").write_text(
        "# P5 calibration\n\n24 snapshots, 96 verifier requests, 768 actor requests. "
        f"Static accuracy: V1={accuracy['V1']:.4f}, V2={accuracy['V2']:.4f}. "
        "Policies S0, S1, S2, S3, S3-Matched, S4 are frozen in P5_PREDICTION_MODEL.json. "
        "S4 uses only actor, task kind and level at deployment.\n", encoding="utf-8")
    return model


def _percentile(values, fraction):
    seq = sorted(values)
    pos = (len(seq) - 1) * fraction
    lo = int(pos)
    hi = min(lo + 1, len(seq) - 1)
    return seq[lo] * (hi - pos) + seq[hi] * (pos - lo)


def score(heldout):
    model_path = PROTOCOL / "P5_PREDICTION_MODEL.json"
    frozen = json.loads((PROTOCOL / "POLICY_FREEZE_SHA256.json").read_text(encoding="utf-8"))
    if hashlib.sha256(model_path.read_bytes()).hexdigest() != frozen["sha256"]:
        raise ValueError("P5 policy freeze hash mismatch")
    model = json.loads(model_path.read_text(encoding="utf-8"))
    rows = _load_jsonl(Path(heldout) / "runs.jsonl")
    if len(rows) != 768:
        raise ValueError("heldout natural crossed matrix incomplete")
    by_task_cell = defaultdict(list)
    for r in rows:
        by_task_cell[(r["task_id"], r["actor_id"], r["verifier_id"])].append(r)
    tasks = sorted({r["task_id"] for r in rows})
    if len(tasks) != 12:
        raise ValueError("expected 12 heldout tasks")
    task_metrics = {}
    for task in tasks:
        for actor in ACTORS:
            for verifier in ("B0", "V1", "V2", "Oracle"):
                cell = by_task_cell[(task, actor, verifier)]
                if len(cell) != 8:
                    raise ValueError("unbalanced heldout cell")
                task_metrics[(task, actor, verifier)] = {
                    "utility": _mean(cell, "utility"),
                    "hard_violation": _mean(cell, "hard_violation"),
                    "collateral_regression": _mean(cell, "collateral_regression"),
                    "clean_state_damage": _mean([r for r in cell if r["state_label"] == "clean"], "hard_violation"),
                    "prompt_tokens": sum(r.get("prompt_tokens", 0) for r in cell),
                    "completion_tokens": sum(r.get("completion_tokens", 0) for r in cell),
                    "latency_ms": sum(r.get("latency_ms", 0) for r in cell)}
    def selected(strategy, task, actor):
        key = _key(actor, _kind(task), task[:2])
        if strategy == "Hindsight":
            return _choose({v: task_metrics[(task, actor, v)]["utility"] for v in CHOICES})
        if strategy.endswith("VerifierOnly"):
            original = strategy.removesuffix("-VerifierOnly")
            v = model["policies"][original][key]
            if v != "B0":
                return v
            return _choose({x: model["predicted_K"][key][x] for x in ("V1", "V2")}, ("V1", "V2"))
        return model["policies"][strategy][key]
    strategies = tuple(model["policies"]) + ("Hindsight",)
    rng = random.Random(1729)
    draws = [rng.choices(tasks, k=len(tasks)) for _ in range(2000)]
    out = {}
    for strategy in strategies + tuple(x + "-VerifierOnly" for x in model["policies"]):
        def metrics(sample):
            chosen = [task_metrics[(task, actor, selected(strategy, task, actor))]
                      for task in sample for actor in ACTORS]
            base = [task_metrics[(task, actor, "B0")] for task in sample for actor in ACTORS]
            regret = statistics.mean(max(task_metrics[(task, actor, v)]["utility"] for v in CHOICES) -
                                     task_metrics[(task, actor, selected(strategy, task, actor))]["utility"]
                                     for task in sample for actor in ACTORS)
            return {"utility": statistics.mean(c["utility"] for c in chosen),
                    "delta_u": statistics.mean(c["utility"] - b["utility"] for c, b in zip(chosen, base)),
                    "regret": regret,
                    **{f: statistics.mean(c[f] for c in chosen) for f in ("hard_violation", "collateral_regression", "clean_state_damage")},
                    **{f: sum(c[f] for c in chosen) for f in ("prompt_tokens", "completion_tokens", "latency_ms")}}
        point = metrics(tasks)
        bootstrap = [metrics(draw)["delta_u"] for draw in draws]
        out[strategy] = {**point, "delta_u_ci95": [_percentile(bootstrap, 0.025), _percentile(bootstrap, 0.975)]}
    errors = []
    for actor, kind, level in STRATA:
        stratum_tasks = [t for t in tasks if _kind(t) == kind and t.startswith(level)]
        key = _key(actor, kind, level)
        for verifier in ("V1", "V2"):
            observed = statistics.mean(task_metrics[(t, actor, verifier)]["utility"] -
                                       task_metrics[(t, actor, "B0")]["utility"] for t in stratum_tasks)
            errors.append(model["predicted_K"][key][verifier] - observed)
    result = {"policies": out, "prediction_error": {
        "MAE": statistics.mean(abs(x) for x in errors),
        "RMSE": math.sqrt(statistics.mean(x * x for x in errors))},
        "bootstrap_iterations": 2000, "base_task_clusters": len(tasks)}
    (PROTOCOL / "P5_POLICY_EVALUATION.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("freeze", "score"))
    p.add_argument("directory")
    args = p.parse_args()
    value = freeze(args.directory) if args.action == "freeze" else score(args.directory)
    print(json.dumps({"action": args.action, "strategies": len(value.get("policies", {}))}))


if __name__ == "__main__":
    main()
