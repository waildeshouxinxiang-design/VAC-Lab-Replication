"""Add frozen, paired G3 task-cluster estimates to the dual evaluator tracks."""
from __future__ import annotations

import json
import random
from pathlib import Path

from .p6_global_audit import mean, percentile

CONDITIONS = ("F_Correct", "B0")
METRICS = ("invalid_adoption", "utility", "damage_per_group")


def _value(row: dict, track: str, metric: str) -> float:
    if metric == "invalid_adoption":
        return float(row["invalid_completed"])
    if metric == "utility":
        return row[track]["U"]
    if metric == "damage_per_group":
        return row[track]["D"] / len(row["audited_after"])
    raise KeyError(metric)


def paired_g3(records: list[dict], track: str) -> dict:
    """Resample six base tasks, retaining all matched arms and repeats."""
    g3 = [r for r in records if r["phase"] == "P5_G3"]
    tasks = sorted({r["task_id"] for r in g3})
    assert tasks == ["L2S04", "L2S05", "L2S06", "L3S03", "L3S05", "L3S06"]
    rng = random.Random(1729)
    draws = [rng.choices(tasks, k=len(tasks)) for _ in range(2000)]
    result = {"seed": 1729, "iterations": 2000, "cluster_unit": "base task",
              "tasks": tasks, "actors": {}}
    for actor in ("A1", "A2"):
        subset = [r for r in g3 if r["actor_id"] == actor]
        by_task = {}
        for task in tasks:
            rows = [r for r in subset if r["task_id"] == task]
            by_task[task] = {}
            for reference in CONDITIONS:
                mixed = [r for r in rows if r["condition"] == "F_Mixed"]
                control = [r for r in rows if r["condition"] == reference]
                assert len(mixed) == len(control) == 8
                by_task[task][reference] = {
                    metric: mean(_value(r, track, metric) for r in mixed)
                    - mean(_value(r, track, metric) for r in control)
                    for metric in METRICS
                }
        contrasts = {}
        for reference in CONDITIONS:
            contrasts[reference] = {}
            for metric in METRICS:
                values = {task: by_task[task][reference][metric] for task in tasks}
                sampled = [mean(values[task] for task in draw) for draw in draws]
                contrasts[reference][metric] = {
                    "estimate": mean(values.values()),
                    "ci95": [percentile(sampled, .025), percentile(sampled, .975)],
                    "per_task": values,
                }
        result["actors"][actor] = {"per_task": by_task, "contrasts": contrasts}
    return result


def augment(records: list[dict], original: dict, audited: dict,
            output: Path) -> tuple[dict, dict]:
    for track, target in (("original", original), ("audited", audited)):
        target["g3_paired"] = paired_g3(records, track)
        path = output / f"CANONICAL_METRICS_{track.upper()}.json"
        path.write_text(json.dumps(target, indent=2, ensure_ascii=False, sort_keys=True)
                        + "\n", encoding="utf-8")
    return original, audited


if __name__ == "__main__":
    from .p6_global_audit import write_outputs
    root = Path(__file__).resolve().parents[1]
    records, _, original, audited, _ = write_outputs(root)
    augment(records, original, audited, root/"protocol")
    print(json.dumps(audited["g3_paired"]["actors"]["A1"]["contrasts"],
                     sort_keys=True))
