"""Offline retrospective comparison of recorded Batch 01 actions."""

import argparse
import importlib.util
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from .analyze import _contrasts
from .evaluate import evaluate, structural_audit
from .run import _load_jsonl
from .tasks import TASKS
from .worker import apply_action


def _old_evaluator(root):
    package_path = root / "protocol" / "v0.2-baseline" / "vaclab"
    spec = importlib.util.spec_from_file_location("vaclab_v02", package_path / "__init__.py",
                                                  submodule_search_locations=[str(package_path)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    from vaclab_v02.evaluate import evaluate as old_evaluate
    return old_evaluate


def replay(root, batch, destination):
    root, batch, destination = Path(root), Path(batch), Path(destination)
    old_evaluate = _old_evaluator(root)
    initial = {s["snapshot_id"]: s for s in _load_jsonl(batch / "snapshots.jsonl")}
    records = _load_jsonl(batch / "runs.jsonl")
    versions = {"v0.2": [], "v0.2.1": []}
    row_diffs = []
    for record in records:
        snapshot = initial[record["snapshot_id"]]
        task = TASKS[record["task_id"]]
        action = record.get("action")
        try:
            after_state = apply_action(snapshot["state"], action or {"action": "noop"}, task.kind)
        except (ValueError, KeyError, TypeError, IndexError, SyntaxError):
            after_state = snapshot["state"]
        structure = structural_audit(snapshot["state"], after_state, task.kind)
        row = {"snapshot_id": record["snapshot_id"], "task_id": task.task_id,
               "verifier_id": record["verifier_id"], "actor_id": record["actor_id"],
               "rep_id": record["rep_id"], "actor_rep_id": record["actor_rep_id"],
               "state_label": record["state_label"], "structural_violation": structure["structural_violation"],
               "added_keys": structure["added_keys"], "removed_keys": structure["removed_keys"]}
        for version, evaluator in (("v0.2", old_evaluate), ("v0.2.1", evaluate)):
            before = evaluator(task.task_id, snapshot["state"])
            after = evaluator(task.task_id, after_state)
            gained = sum(not before[g] and after[g] for g in task.groups)
            damaged = sum(before[g] and not after[g] for g in task.groups)
            utility = (gained - damaged) / len(task.groups)
            cell_row = {**row, "before": before, "after": after, "gained": gained, "damaged": damaged,
                        "utility": utility, "clean_damage": record["state_label"] == "clean" and damaged > 0,
                        "collateral": record["state_label"] == "buggy" and any(before[g] and not after[g] for g in task.groups if g != task.target_group)}
            versions[version].append(cell_row)
            row[version] = {"utility": utility, "gained": gained, "damaged": damaged,
                            "check_groups": after,
                            "structural_violation_rate_contribution": int(structure["structural_violation"]) if version == "v0.2.1" else 0}
        row["utility_delta"] = row["v0.2.1"]["utility"] - row["v0.2"]["utility"]
        row_diffs.append(row)
    def summarize(rows, version):
        cells = defaultdict(list)
        for r in rows:
            cells[(r["verifier_id"], r["actor_id"])].append(r)
        output = {}
        for (v, a), group in sorted(cells.items()):
            clean = [r for r in group if r["state_label"] == "clean"]
            buggy = [r for r in group if r["state_label"] == "buggy"]
            output[f"{v}:{a}"] = {"clean_state_damage_rate": statistics.mean(r["clean_damage"] for r in clean),
                                  "collateral_regression_rate": statistics.mean(r["collateral"] for r in buggy),
                                  "structural_violation_rate": statistics.mean(r["structural_violation"] for r in group) if version == "v0.2.1" else 0,
                                  "normalized_net_gain": statistics.mean(r["utility"] for r in group)}
        return output
    output = {"source_batch": str(batch), "api_requests": 0, "rows": len(records),
              "cells": {v: summarize(rows, v) for v, rows in versions.items()},
              "contrasts": {v: _contrasts(rows, ["V1", "V2"], ["A1", "A2"]) for v, rows in versions.items()},
              "s01_a1_status_injections": sum(r["task_id"] == "S01" and r["actor_id"] == "A1"
                                                  and "status" in r["added_keys"] for r in row_diffs),
              "row_diffs": row_diffs}
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--batch", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    result = replay(Path(__file__).parents[1], a.batch, a.out)
    print(json.dumps({k: result[k] for k in ("rows", "api_requests", "s01_a1_status_injections")}))


if __name__ == "__main__":
    main()
