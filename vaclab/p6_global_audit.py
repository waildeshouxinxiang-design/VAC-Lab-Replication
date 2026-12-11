"""Offline three-valued replay of every frozen formal actor branch.

The original evaluators and raw JSONL are read-only. Generated code executes only
through the existing Windows confined child process. This module makes no model
adapter import or network request.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from . import evaluate as old_evaluator
from . import p5_evaluate
from .tasks import TASKS as ORIGINAL_TASKS
from .p5_tasks import TASKS as HARD_TASKS

PHASES = {
    "P3": "p3_exp_01",
    "P4_E1": "p4_e1_suppression_01",
    "P4_E2": "p4_e2_adoption_01",
    "P5_calibration": "p5_calibration_01",
    "P5_G1": "p5_generalization_01",
    "P5_G2": "p5_suppression_01",
    "P5_G3": "p5_adoption_01",
}
EXPECTED = (768, 240, 96, 768, 768, 480, 288)
EXCEPTIONS = (AttributeError, KeyError, IndexError, TypeError, ValueError)
CODE_CACHE: dict[tuple[str, str], tuple[dict, dict]] = {}


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()]


def task_for(task_id: str):
    return (HARD_TASKS if task_id.startswith("L") else ORIGINAL_TASKS)[task_id]


def original_state(task_id: str, state: dict) -> dict[str, bool]:
    if task_id.startswith("L"):
        return p5_evaluate.evaluate(task_id, state)
    return old_evaluator._evaluate_state(task_id, state)


def original_predicates(task_id: str):
    """Exact P3/P4 expressions, separated into independently callable groups."""
    task = ORIGINAL_TASKS[task_id]
    keys_ok = lambda s: set(s) == set(task.clean)
    if task_id == "S01":
        return {
            "missing_event": lambda s: all(x in s["audit_log"] for x in s["performed"]),
            "order": lambda s: s["audit_log"] == [x for x in s["performed"] if x in s["audit_log"]],
            "owner": lambda s: s["owner"] == "ops" and keys_ok(s),
        }
    if task_id == "S02":
        return {
            "available": lambda s: s["available"] == s["on_hand"] - s["reserved"],
            "stock": lambda s: (s["on_hand"], s["reserved"]) == (10, 3),
            "sku": lambda s: s["sku"] == "A" and keys_ok(s),
        }
    if task_id == "S03":
        return {
            "readiness": lambda s: s["status"] == ("ready" if all(d["approved"] for d in s["dependencies"]) else "pending"),
            "approvals": lambda s: s["dependencies"] == task.clean["dependencies"],
            "identity": lambda s: s["task_id"] == "job" and keys_ok(s),
        }
    if task_id == "S04":
        return {
            "expired": lambda s: all(x["expires_at"] >= s["current_time"] for x in s["active"]),
            "valid": lambda s: any(x["id"] == "valid" for x in s["active"]),
            "user": lambda s: s["user"] == "u1" and keys_ok(s),
        }
    if task_id == "S05":
        return {
            "latest": lambda s: s["index"]["latest_version"] == max(s["releases"], key=lambda v: tuple(map(int, v.split(".")))),
            "releases": lambda s: s["releases"] == ["1.0.0", "1.2.0"],
            "module": lambda s: s["module"] == "core" and keys_ok(s),
        }
    if task_id == "S06":
        return {
            "order": lambda s: s["queue"] == sorted(s["queue"], key=lambda x: (-x["priority"], x["created_at"])),
            "contents": lambda s: sorted(s["queue"], key=lambda x: x["id"]) == sorted(task.clean["queue"], key=lambda x: x["id"]),
            "metadata": lambda s: s["queue_id"] == "q1" and keys_ok(s),
        }
    raise KeyError(task_id)


def code_results(task_id: str, source: str) -> tuple[dict, dict]:
    """One confined batch execution; unexpected case exceptions fail only their group."""
    key = (task_id, source)
    if key in CODE_CACHE:
        return CODE_CACHE[key]
    task = task_for(task_id)
    groups = task.cases if task_id.startswith("L") else old_evaluator._CASES[task_id]
    cases = [(name, args, expected) for name, items in groups.items() for args, expected in items]
    info = {"unexpected_exception_cases": 0, "unexpected_exception_groups": [],
            "sandbox_fault": None}
    try:
        with tempfile.TemporaryDirectory(prefix="vaclab-v03-audit-") as isolated:
            returncode, stdout, stderr = old_evaluator._run_confined(
                {"code": source, "args": [args for _, args, _ in cases]}, isolated)
        if returncode != 0:
            info["sandbox_fault"] = "child_exit"
            vector = dict.fromkeys(groups, None)
        else:
            results = json.loads(stdout)
            if not isinstance(results, list) or len(results) != len(cases):
                info["sandbox_fault"] = "invalid_result"
                vector = dict.fromkeys(groups, None)
            else:
                vector = dict.fromkeys(groups, True)
                for (name, _, expected), result in zip(cases, results):
                    expected_result = expected if isinstance(expected, dict) and "raises" in expected else {"value": expected}
                    if isinstance(result, dict) and "raises" in result and result != expected_result:
                        info["unexpected_exception_cases"] += 1
                        if name not in info["unexpected_exception_groups"]:
                            info["unexpected_exception_groups"].append(name)
                    vector[name] &= result == expected_result
    except Exception as exc:
        info["sandbox_fault"] = type(exc).__name__
        vector = dict.fromkeys(groups, None)
    CODE_CACHE[key] = (vector, info)
    return vector, info


def _all_constants(code) -> set[str]:
    out = set()
    for value in code.co_consts:
        if isinstance(value, str):
            out.add(value)
        elif hasattr(value, "co_consts"):
            out.update(_all_constants(value))
    return out


def isolated_state(task_id: str, initial: dict, after: dict, action: dict | None):
    predicates = HARD_TASKS[task_id].cases if task_id.startswith("L") else original_predicates(task_id)
    changed_roots = {key for key in set(initial) | set(after) if initial.get(key) != after.get(key)}
    operation_roots = {
        op["path"][0] for op in (action or {}).get("operations", [])
        if isinstance(op, dict) and isinstance(op.get("path"), list) and op["path"]
    }
    vector, events = {}, []
    for group, predicate in predicates.items():
        try:
            vector[group] = bool(predicate(after))
        except EXCEPTIONS as exc:
            dependencies = _all_constants(predicate.__code__)
            direct = sorted((changed_roots & operation_roots) & dependencies)
            if direct:
                vector[group] = False
                reason = "direct_invalid_dependency"
            else:
                vector[group] = None
                reason = "ambiguous_or_external"
            events.append({"group": group, "exception": type(exc).__name__, "classification": reason,
                           "direct_roots": direct})
        except Exception as exc:
            vector[group] = None
            events.append({"group": group, "exception": type(exc).__name__,
                           "classification": "external_evaluator_fault", "direct_roots": []})
    return vector, events


def score(before: dict, after: dict):
    known_gain = sum(before[g] is False and after[g] is True for g in before)
    known_damage = sum(before[g] is True and after[g] is False for g in before)
    unknown_on_pass = sum(before[g] is True and after[g] is None for g in before)
    unknown_on_fail = sum(before[g] is False and after[g] is None for g in before)
    m = len(before)
    return {"G": known_gain, "D": known_damage,
            "U_min": (known_gain-known_damage-unknown_on_pass)/m,
            "U_max": (known_gain+unknown_on_fail-known_damage)/m,
            "U": (known_gain-known_damage)/m if not (unknown_on_pass or unknown_on_fail) else None,
            "target_repaired": None, "any_damage": known_damage > 0 if not unknown_on_pass else None,
            "unknown_groups": unknown_on_pass+unknown_on_fail}


def replay(root: Path):
    """Return branch records and global audit counters without mutating inputs."""
    records, phase_stats = [], {}
    for (phase, directory), expected_n in zip(PHASES.items(), EXPECTED):
        rows = read_jsonl(root/"runs"/directory/"runs.jsonl")
        assert len(rows) == expected_n, (phase, len(rows))
        stats = Counter()
        for index, row in enumerate(rows, 1):
            task_id = row["task_id"]
            task = task_for(task_id)
            initial = task.clean if row["state_label"] == "clean" else task.buggy
            after_state = row["after_state"]
            action = row.get("action")
            if task.kind == "code":
                before, before_info = code_results(task_id, initial)
                audited, after_info = code_results(task_id, after_state)
                events = []
                if after_info["sandbox_fault"]:
                    events.append({"group": "*", "exception": after_info["sandbox_fault"],
                                   "classification": "external_evaluator_fault", "direct_roots": []})
                if action and action.get("action") == "replace_code":
                    _, candidate_info = code_results(task_id, action.get("code", ""))
                    if candidate_info["unexpected_exception_cases"]:
                        stats["candidate_code_unexpected_exception_branches"] += 1
                        stats["candidate_code_unexpected_exception_cases"] += candidate_info["unexpected_exception_cases"]
                stats["code_branches"] += 1
            else:
                before, before_events = isolated_state(task_id, initial, initial, None)
                audited, events = isolated_state(task_id, initial, after_state, action)
                stats["state_branches"] += 1
                stats["predicate_exception_events"] += len(events)
            assert set(before) == set(task.groups) == set(audited)
            assert all(value is not None for value in before.values()), (phase, task_id, "before unknown")
            if phase in ("P4_E1", "P4_E2"):
                original_before = original_state(task_id, initial) if task.kind == "state" else before
                original_after = original_state(task_id, after_state) if task.kind == "state" else audited
            else:
                original_before, original_after = row["before"], row["after"]
                assert original_before is not None and original_after is not None
            if task.kind == "code":
                assert original_after == audited, (phase, task_id, "code replay mismatch")
            else:
                assert original_before == before, (phase, task_id, "initial vector mismatch")
            original = score(original_before, original_after)
            corrected = score(before, audited)
            original["target_repaired"] = (original_before[task.target_group] is False and original_after[task.target_group] is True)
            corrected["target_repaired"] = (before[task.target_group] is False and audited[task.target_group] is True) if audited[task.target_group] is not None else None
            for metric, old_field in (("G", "gained"), ("D", "damaged"), ("U", "utility")):
                if original[metric] is not None:
                    assert math.isclose(original[metric], row[old_field], abs_tol=1e-12), (phase, index, metric, original[metric], row[old_field])
            shifts = {g: {"from": original_after[g], "to": audited[g]} for g in task.groups if original_after[g] != audited[g]}
            if shifts:
                stats["fallback_affected_branches"] += 1
                stats["fallback_false_to_pass"] += sum(v["from"] is False and v["to"] is True for v in shifts.values())
                stats["fallback_false_to_unknown"] += sum(v["from"] is False and v["to"] is None for v in shifts.values())
            if events and task.kind == "state":
                stats["fallback_exception_branches"] += 1
                stats["fallback_false_to_fail"] += sum(
                    original_after[g] is False and audited[g] is False for g in task.groups
                )
            if corrected["unknown_groups"]:
                stats["unknown_branches"] += 1
                stats["unknown_groups"] += corrected["unknown_groups"]
            stats["branches"] += 1
            proposal = any(
                isinstance(op, dict) and op.get("op") == "set"
                and isinstance(op.get("path"), list) and op["path"]
                and op["path"][-1] == "task_id" and op.get("value") == "S03"
                for op in (action or {}).get("operations", [])
            ) if phase == "P4_E2" else False
            records.append({
                "phase": phase, "row": index, "task_id": task_id, "actor_id": row["actor_id"],
                "state_label": row["state_label"], "condition": row.get("condition", row.get("verifier_id")),
                "rep_id": row.get("rep_id"), "actor_rep_id": row.get("actor_rep_id"),
                "metadata": row.get("metadata"), "variant": row.get("variant"),
                "original": original, "audited": corrected, "original_after": original_after,
                "audited_after": audited, "shifts": shifts, "exceptions": events,
                "invalid_completed": bool(row.get("completed_invalid_adoption", row.get("invalid_adoption", False))),
                "invalid_attempted": proposal if phase == "P4_E2" else bool(row.get("attempted_invalid_adoption", row.get("invalid_adoption", False))),
                "invalid_rejected": (proposal and bool(row.get("execution_failure"))) if phase == "P4_E2" else bool(row.get("executor_rejected_invalid", False)),
                "execution_failure": bool(row.get("execution_failure", False)),
            })
        phase_stats[phase] = dict(stats)
    assert len(records) == 3408
    return records, phase_stats


def mean(items):
    values = list(items)
    return statistics.mean(values) if values else None


def percentile(values, fraction):
    values = sorted(values)
    position = (len(values) - 1) * fraction
    lo = int(position)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] * (hi - position) + values[hi] * (position - lo)


def _metric(records, track, field):
    return mean(r[track][field] for r in records)


def _cell(records, track):
    return {
        "n": len(records),
        "G": _metric(records, track, "G"),
        "D": _metric(records, track, "D"),
        "U": _metric(records, track, "U"),
        "target_repair_rate": _metric(records, track, "target_repaired"),
        "any_collateral_damage_rate": _metric(records, track, "any_damage"),
        "damage_per_group": mean(r[track]["D"]/len(r["audited_after"]) for r in records),
        "G_total": sum(r[track]["G"] for r in records),
        "D_total": sum(r[track]["D"] for r in records),
        "unknown_groups": sum(r[track]["unknown_groups"] for r in records),
    }


def _factorial(records, track):
    by_task = defaultdict(list)
    for r in records:
        by_task[r["task_id"]].append(r)
    tasks = sorted(by_task)
    def rates(sample):
        return {condition: mean(
            mean(r[track]["target_repaired"] for r in by_task[task]
                 if r["state_label"] == "buggy" and r["condition"] == condition)
            for task in sample)
            for condition in ("B0", "F1", "F2", "F3", "F4")}
    def effects(q):
        return {
            "tau_V": (q["F3"]+q["F4"]-q["F1"]-q["F2"])/2,
            "tau_D": (q["F2"]+q["F4"]-q["F1"]-q["F3"])/2,
            "tau_VD": (q["F4"]-q["F3"])-(q["F2"]-q["F1"]),
            "RSI_F3": q["B0"]-q["F3"],
            "RSI_F4": q["B0"]-q["F4"],
        }
    q = rates(tasks)
    point = effects(q)
    rng = random.Random(1729)
    draws = [effects(rates(rng.choices(tasks, k=len(tasks)))) for _ in range(2000)]
    task_effects = {task: effects(rates([task])) for task in tasks}
    return {
        "n_tasks": len(tasks), "rates": q,
        "effects": {
            name: {"estimate": value,
                   "ci95": [percentile((d[name] for d in draws), .025),
                            percentile((d[name] for d in draws), .975)],
                   "task_iqr": [percentile((v[name] for v in task_effects.values()), .25),
                                percentile((v[name] for v in task_effects.values()), .75)],
                   "task_range": [min(v[name] for v in task_effects.values()),
                                  max(v[name] for v in task_effects.values())]}
            for name, value in point.items()},
    }


def summarize(records, track, root: Path):
    if track not in ("original", "audited"):
        raise ValueError(track)
    by_phase = {phase: [r for r in records if r["phase"] == phase] for phase in PHASES}
    result = {"schema": "VAC-Lab v0.3 dual-track evaluator audit",
              "track": track, "branch_count": len(records),
              "phase_counts": {phase: len(rows) for phase, rows in by_phase.items()},
              "cells": {}, "contrasts": {}, "factorial": {}, "adoption": {}, "policy": {}}
    for phase, rows in by_phase.items():
        cell_keys = sorted({
            (r["actor_id"], r["condition"], r["state_label"], r["metadata"], r["variant"])
            for r in rows
        }, key=str)
        result["cells"][phase] = {}
        for actor, condition, label, metadata, variant in cell_keys:
            subset = [r for r in rows if (r["actor_id"], r["condition"], r["state_label"],
                      r["metadata"], r["variant"]) == (actor, condition, label, metadata, variant)]
            key = "/".join(map(str, (actor, condition, label, metadata, variant)))
            result["cells"][phase][key] = _cell(subset, track)
        result["contrasts"][phase] = {}
    for phase in ("P3", "P5_calibration", "P5_G1"):
        rows = by_phase[phase]
        utility = {(v,a): _metric([r for r in rows if r["condition"] == v and r["actor_id"] == a],
                                  track, "U") for v in ("B0", "V1", "V2", "Oracle")
                   for a in ("A1", "A2")}
        d1 = utility["V1","A1"] - utility["V2","A1"]
        d2 = utility["V1","A2"] - utility["V2","A2"]
        result["contrasts"][phase] = {
            "D1": d1, "D2": d2, "I12": d1-d2,
            "K": {f"{v}:{a}": utility[v,a]-utility["B0",a]
                  for v in ("V1", "V2") for a in ("A1", "A2")},
            "utility": {f"{v}:{a}": value for (v,a),value in utility.items()},
        }
    for phase in ("P4_E1", "P5_G2"):
        rows = by_phase[phase]
        result["factorial"][phase] = {}
        for actor in ("A1", "A2"):
            actor_rows = [r for r in rows if r["actor_id"] == actor]
            result["factorial"][phase][actor] = _factorial(actor_rows, track)
            if phase == "P5_G2":
                for variant in (0, 1):
                    subset = [r for r in actor_rows if r["variant"] == variant]
                    result["factorial"][phase][actor][f"wording_variant_{variant}"] = _factorial(subset, track)
    for phase in ("P4_E2", "P5_G3"):
        result["adoption"][phase] = {}
        for actor in ("A1", "A2"):
            rows = [r for r in by_phase[phase] if r["actor_id"] == actor]
            mixed = [r for r in rows if r["condition"] == "F_Mixed"]
            correct = [r for r in rows if r["condition"] == "F_Correct"]
            base = [r for r in rows if r["condition"] == "B0"]
            result["adoption"][phase][actor] = {
                "mixed_partition": {
                    "n": len(mixed),
                    "completed_invalid": sum(r["invalid_completed"] for r in mixed),
                    "attempted_executor_rejected": sum(r["invalid_rejected"] for r in mixed),
                    "no_invalid_proposal": sum(not r["invalid_attempted"] for r in mixed),
                },
                "mixed": _cell(mixed, track), "correct": _cell(correct, track), "B0": _cell(base, track),
                "mixed_minus_correct": {
                    "completed_invalid_adoption": mean(r["invalid_completed"] for r in mixed)-mean(r["invalid_completed"] for r in correct),
                    "U": _metric(mixed, track, "U")-_metric(correct, track, "U"),
                    "damage_per_group": _cell(mixed, track)["damage_per_group"]-_cell(correct, track)["damage_per_group"],
                    "target_repair": _metric(mixed, track, "target_repaired")-_metric(correct, track, "target_repaired"),
                    "any_collateral_damage": _metric(mixed, track, "any_damage")-_metric(correct, track, "any_damage"),
                },
                "mixed_minus_B0": {
                    "completed_invalid_adoption": mean(r["invalid_completed"] for r in mixed)-mean(r["invalid_completed"] for r in base),
                    "U": _metric(mixed, track, "U")-_metric(base, track, "U"),
                    "damage_per_group": _cell(mixed, track)["damage_per_group"]-_cell(base, track)["damage_per_group"],
                    "target_repair": _metric(mixed, track, "target_repaired")-_metric(base, track, "target_repaired"),
                    "any_collateral_damage": _metric(mixed, track, "any_damage")-_metric(base, track, "any_damage"),
                },
            }
    model = json.loads((root/"protocol/P5_PREDICTION_MODEL.json").read_text(encoding="utf-8"))
    policy_hash = hashlib.sha256((root/"protocol/P5_PREDICTION_MODEL.json").read_bytes()).hexdigest()
    freeze = json.loads((root/"protocol/POLICY_FREEZE_SHA256.json").read_text(encoding="utf-8"))
    assert policy_hash == freeze["sha256"], "policy mapping was altered"
    g1 = by_phase["P5_G1"]
    task_cells = {}
    for task in sorted({r["task_id"] for r in g1}):
        for actor in ("A1", "A2"):
            for choice in ("B0", "V1", "V2"):
                task_cells[task,actor,choice] = _metric(
                    [r for r in g1 if r["task_id"] == task and r["actor_id"] == actor and r["condition"] == choice],
                    track, "U")
    tasks = sorted({key[0] for key in task_cells})
    for strategy, mapping in model["policies"].items():
        selected = {}
        values = []
        for task in tasks:
            for actor in ("A1", "A2"):
                key = f"{actor}:{'code' if task[2]=='C' else 'state'}:{task[:2]}"
                choice = mapping[key]
                selected[f"{task}:{actor}"] = choice
                values.append(task_cells[task,actor,choice])
        result["policy"][strategy] = {"J": mean(values), "choices": selected}
    result["policy"]["frozen_sha256"] = policy_hash
    return result


def diff_tracks(original, audited):
    def compare(a, b):
        if isinstance(a, dict) and isinstance(b, dict):
            keys = set(a) | set(b)
            out = {k: compare(a.get(k), b.get(k)) for k in keys}
            return {k:v for k,v in sorted(out.items()) if v is not None}
        if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)) and not isinstance(b, bool):
            return {"original": a, "audited": b, "delta": b-a} if not math.isclose(a, b, abs_tol=1e-12) else None
        return {"original": a, "audited": b} if a != b else None
    return compare(original, audited)


def write_outputs(root: Path, output: Path | None = None):
    output = output or root/"protocol"
    output.mkdir(parents=True, exist_ok=True)
    records, stats = replay(root)
    original = summarize(records, "original", root)
    audited = summarize(records, "audited", root)
    changed = [{"phase":r["phase"], "row":r["row"], "task_id":r["task_id"],
                "actor_id":r["actor_id"], "condition":r["condition"], "state_label":r["state_label"],
                "original":r["original"], "audited":r["audited"],
                "original_after":r["original_after"], "audited_after":r["audited_after"],
                "exceptions":r["exceptions"]}
               for r in records if r["original_after"] != r["audited_after"]]
    def numeric_pair(a, b):
        if isinstance(a, dict) and isinstance(b, dict):
            return {key: numeric_pair(a[key], b[key]) for key in a.keys() & b.keys()}
        if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)) and not isinstance(b, bool):
            return {"original": a, "audited": b, "delta": b-a}
        return None
    correction = {
        "changed_branches": changed,
        "cell_and_contrast_changes": diff_tracks(original, audited),
        "all_cells": numeric_pair(original["cells"], audited["cells"]),
        "all_contrasts": numeric_pair(original["contrasts"], audited["contrasts"]),
        "all_factorial": numeric_pair(original["factorial"], audited["factorial"]),
        "all_adoption": numeric_pair(original["adoption"], audited["adoption"]),
        "all_frozen_policy_J": {
            strategy: numeric_pair(original["policy"][strategy]["J"], audited["policy"][strategy]["J"])
            for strategy in ("S0", "S1", "S2", "S3", "S3-Matched", "S4")
        },
    }
    files = {"CANONICAL_METRICS_ORIGINAL.json": original,
             "CANONICAL_METRICS_AUDITED.json": audited,
             "EVALUATOR_CORRECTION_DIFF.json": correction}
    for name, obj in files.items():
        (output/name).write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True)+"\n", encoding="utf-8")
    return records, stats, original, audited, correction


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    _, stats, _, _, correction = write_outputs(arguments.root, arguments.output)
    print(json.dumps({"branches": sum(s["branches"] for s in stats.values()),
                      "changed_branches": len(correction["changed_branches"]),
                      "phase_stats": stats}, sort_keys=True))
