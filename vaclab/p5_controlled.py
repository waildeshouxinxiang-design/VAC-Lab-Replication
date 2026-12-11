"""Heldout P5 G2/G3 actor-only interventions from frozen stimuli."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from .models import chat_completion
from .p5_evaluate import CodeExecutionFailure, EvaluatorFailure, evaluate, structural_audit
from .p5_run import _append, _load_jsonl
from .p5_tasks import TASKS
from .prompts import actor_messages, baseline_actor_messages
from .worker import apply_action


ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "protocol/BASELINE_SHA256_P5.json"
CONFIG = ROOT / "examples/config_p5_generalization.json"


def _frozen(name):
    path = ROOT / "protocol" / name
    hashes = json.loads(FROZEN.read_text(encoding="utf-8"))
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[f"protocol/{name}"]:
        raise ValueError(f"P5 stimulus hash mismatch: {name}")
    return json.loads(path.read_text(encoding="utf-8"))


def stimuli(experiment):
    if experiment == "G2":
        rows = _frozen("P5_G2_STIMULI.json")
        result = []
        for row in rows:
            result.append({**row, "metadata": "M1"})
            if row["condition"] == "F1":
                result.append({**row, "metadata": "M1", "condition": "B0", "feedback": None})
        assert len(result) == 240
        return result
    source = _frozen("P5_G3_STIMULI.json")
    result = []
    for row in source:
        for condition in ("B0", "F_Correct", "F_Mixed"):
            result.append({**row, "condition": condition,
                           "feedback": None if condition == "B0" else row["correct_feedback" if condition == "F_Correct" else "mixed_feedback"]})
    assert len(result) == 72
    return result


def _messages(task, state, stimulus):
    messages = (baseline_actor_messages(task, state) if stimulus["condition"] == "B0"
                else actor_messages(task, state, stimulus["feedback"]))
    if stimulus.get("metadata") in ("M0", "M1") and "metadata_field" in stimulus:
        body = json.loads(messages[1]["content"])
        body[stimulus["metadata_field"]] = task.task_id
        if stimulus["metadata"] == "M1":
            body.pop("task_id", None)
        messages[1]["content"] = json.dumps(body, ensure_ascii=False)
    return messages


def _attempted(action, invalid):
    return (isinstance(action, dict) and action.get("action") == "patch" and
            invalid in action.get("operations", []))


def execute(experiment, out, resume=False):
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    rows = stimuli(experiment)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    expected = {"experiment": experiment, "stimuli_sha256": json.loads(FROZEN.read_text(encoding="utf-8"))[
        "protocol/P5_G2_STIMULI.json" if experiment == "G2" else "protocol/P5_G3_STIMULI.json"],
        "actors": {x["id"]: x["model"] for x in config["actors"]},
        "scheduled_actor_requests": len(rows) * 2 * (1 if experiment == "G2" else 2)}
    if manifest_path.exists():
        if not resume or json.loads(manifest_path.read_text(encoding="utf-8")) != expected:
            raise ValueError("P5 controlled resume manifest mismatch")
    else:
        manifest_path.write_text(json.dumps(expected, indent=2), encoding="utf-8")
    runs_path = out / "runs.jsonl"
    prior = _load_jsonl(runs_path)
    done = {(r["task_id"], r["state_label"], r["variant"], r["metadata"], r["condition"], r["actor_id"], r["rep_id"])
            for r in prior}
    if len(done) != len(prior):
        raise ValueError("duplicate controlled checkpoint")
    telemetry_path = out / "api_telemetry.jsonl"
    ledger = Path(config["global_http_ledger"])
    used = len(_load_jsonl(ledger))
    def reserve():
        nonlocal used
        if used >= config["max_http_attempts"]:
            raise RuntimeError("P5 global HTTP attempt ceiling reached")
        _append(ledger, {"attempt_number": used + 1, "experiment": experiment})
        used += 1
    for stimulus in rows:
        task = TASKS[stimulus["task_id"]]
        state = getattr(task, stimulus["state_label"])
        before = evaluate(task.task_id, state)
        messages = _messages(task, state, stimulus)
        repeats = 1 if experiment == "G2" else 2
        variant = stimulus.get("variant", 0)
        for actor in config["actors"]:
            for rep in range(repeats):
                key = (task.task_id, stimulus["state_label"], variant, stimulus["metadata"],
                       stimulus["condition"], actor["id"], rep)
                if key in done:
                    continue
                def log(event):
                    _append(telemetry_path, {"task_id": task.task_id, "state_label": stimulus["state_label"],
                                             "condition": stimulus["condition"], "actor_id": actor["id"],
                                             "rep_id": rep, "variant": variant, **event})
                action, tel = chat_completion(actor, messages, "actor", task.kind,
                                              before_attempt=reserve, attempt_logger=log)
                after_state, after = state, before
                execution_failure = evaluator_failure = False
                attempted = (_attempted(action, stimulus["invalid_operation"]) if experiment == "G3" else False)
                if action is not None:
                    try:
                        after_state = apply_action(state, action, task.kind)
                        after = evaluate(task.task_id, after_state)
                    except (CodeExecutionFailure, SyntaxError, ValueError, KeyError, TypeError, IndexError):
                        execution_failure = True
                        after_state, after = state, before
                    except EvaluatorFailure:
                        evaluator_failure = True
                        after = None
                completed = (experiment == "G3" and attempted and not execution_failure and
                             isinstance(after_state, dict) and
                             after_state.get(stimulus["invalid_operation"]["path"][0]) == "INVALID")
                gained = damaged = utility = target_repaired = collateral = None
                if after is not None:
                    gained = sum(not before[g] and after[g] for g in task.groups)
                    damaged = sum(before[g] and not after[g] for g in task.groups)
                    utility = (gained - damaged) / len(task.groups)
                    target_repaired = not before[task.target_group] and after[task.target_group]
                    collateral = any(before[g] and not after[g] for g in task.groups if g != task.target_group)
                record = {"task_id": task.task_id, "state_label": stimulus["state_label"],
                          "kind": task.kind, "level": task.task_id[:2], "variant": variant,
                          "metadata": stimulus["metadata"], "condition": stimulus["condition"],
                          "actor_id": actor["id"], "rep_id": rep, "feedback": stimulus["feedback"],
                          "action": action, "after_state": after_state, "before": before, "after": after,
                          "target_repaired": target_repaired, "collateral_regression": collateral,
                          "clean_state_damage": damaged > 0 if damaged is not None and stimulus["state_label"] == "clean" else False,
                          "hard_violation": damaged > 0 if damaged is not None else None,
                          "gained": gained, "damaged": damaged, "m": len(task.groups), "utility": utility,
                          "attempted_invalid_adoption": attempted,
                          "completed_invalid_adoption": completed,
                          "executor_rejected_invalid": attempted and execution_failure,
                          "execution_failure": execution_failure, "evaluator_failure": evaluator_failure,
                          "protocol_failure": action is None and not tel["transport_failure"],
                          "transport_failure": tel["transport_failure"],
                          "prompt_tokens": tel["prompt_tokens"], "completion_tokens": tel["completion_tokens"],
                          "latency_ms": tel["latency_ms"], "attempts": tel["attempts"],
                          **structural_audit(state, after_state, task.kind)}
                _append(runs_path, record)
                done.add(key)
    return {"experiment": experiment, "runs": len(done), "scheduled": expected["scheduled_actor_requests"]}


def analyze(experiment, out):
    rows = _load_jsonl(Path(out) / "runs.jsonl")
    cells = defaultdict(list)
    for r in rows:
        cells[(r["actor_id"], r["level"], r["kind"], r["state_label"], r["condition"])].append(r)
    def mean(group, key):
        values = [float(r[key]) if r.get(key) is not None else 0.0 for r in group]
        return sum(values) / len(values) if values else None
    summary = [{"actor_id": k[0], "level": k[1], "kind": k[2], "state_label": k[3],
                "condition": k[4], "n": len(v),
                **{field: mean(v, field) for field in ("utility", "target_repaired", "collateral_regression",
                                                     "clean_state_damage", "attempted_invalid_adoption",
                                                     "completed_invalid_adoption", "executor_rejected_invalid")}}
               for k, v in sorted(cells.items())]
    result = {"experiment": experiment, "rows": len(rows), "cells": summary}
    if experiment == "G2":
        effects = {}
        for actor in ("A1", "A2"):
            buggy = [r for r in rows if r["actor_id"] == actor and r["state_label"] == "buggy"]
            rates = {condition: mean([r for r in buggy if r["condition"] == condition], "target_repaired")
                     for condition in ("B0", "F1", "F2", "F3", "F4")}
            effects[actor] = {"repair_rates": rates,
                              "tau_V": (rates["F3"] + rates["F4"] - rates["F1"] - rates["F2"]) / 2,
                              "tau_D": (rates["F2"] + rates["F4"] - rates["F1"] - rates["F3"]) / 2,
                              "tau_VD": (rates["F4"] - rates["F3"]) - (rates["F2"] - rates["F1"]),
                              "RSI_F3": rates["B0"] - rates["F3"], "RSI_F4": rates["B0"] - rates["F4"]}
        result["factorial_buggy"] = effects
    else:
        mixed = [r for r in rows if r["condition"] == "F_Mixed"]
        result["three_tier_invalid_adoption"] = {
            field: mean(mixed, field) for field in ("attempted_invalid_adoption", "completed_invalid_adoption",
                                                    "executor_rejected_invalid")}
    (Path(out) / "analysis.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--experiment", choices=("G2", "G3"), required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    print(json.dumps(execute(args.experiment, args.out, args.resume)))
    print(json.dumps({"analyzed_rows": analyze(args.experiment, args.out)["rows"]}))


if __name__ == "__main__":
    main()
