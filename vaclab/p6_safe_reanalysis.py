"""Read-only cross-platform reanalysis of saved trajectories.

This path never imports the candidate-code evaluator or invokes a subprocess.
It checks the archive inventory, recomputes saved check-vector scores where
vectors are recorded, and summarizes all formal branch metrics. The Windows
confined replay remains the stronger evaluation gate.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path


PHASES = {
    "P3": ("p3_exp_01", 768),
    "P4_E1": ("p4_e1_suppression_01", 240),
    "P4_E2": ("p4_e2_adoption_01", 96),
    "P5_calibration": ("p5_calibration_01", 768),
    "P5_G1": ("p5_generalization_01", 768),
    "P5_G2": ("p5_suppression_01", 480),
    "P5_G3": ("p5_adoption_01", 288),
}


def verify(package: Path) -> dict:
    package = package.resolve()
    inventory = json.loads((package / "REPLICATION_SHA256.json").read_text(encoding="utf-8"))
    for name, expected in inventory["files"].items():
        path = (package / name).resolve()
        if not path.is_relative_to(package) or not path.is_file():
            raise AssertionError(f"Missing or unsafe inventory entry: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise AssertionError(f"Inventory digest mismatch: {name}")
    summary = {}
    vector_rows = 0
    for phase, (folder, expected_count) in PHASES.items():
        rows = [json.loads(line) for line in
                (package / "raw_data/runs" / folder / "runs.jsonl")
                .read_text(encoding="utf-8-sig").splitlines()]
        if len(rows) != expected_count:
            raise AssertionError(f"Unexpected {phase} branch count: {len(rows)}")
        utility_sum = 0.0
        utility_count = 0
        for index, row in enumerate(rows, 1):
            before, after = row.get("before"), row.get("after")
            if isinstance(before, dict) and isinstance(after, dict):
                if set(before) != set(after) or len(before) != row.get("m"):
                    raise AssertionError(f"Invalid saved check vector: {phase}/{index}")
                gained = sum(before[g] is False and after[g] is True for g in before)
                damaged = sum(before[g] is True and after[g] is False for g in before)
                if gained != row["gained"] or damaged != row["damaged"]:
                    raise AssertionError(f"Saved gain/damage mismatch: {phase}/{index}")
                if all(value is not None for value in [*before.values(), *after.values()]):
                    calculated = (gained - damaged) / len(before)
                    if not math.isclose(calculated, row["utility"], abs_tol=1e-12):
                        raise AssertionError(f"Saved utility mismatch: {phase}/{index}")
                vector_rows += 1
            elif phase not in ("P4_E1", "P4_E2"):
                raise AssertionError(f"Missing saved check vector: {phase}/{index}")
            utility = row.get("utility")
            if isinstance(utility, (int, float)) and not isinstance(utility, bool):
                utility_sum += utility
                utility_count += 1
        summary[phase] = {
            "branches": len(rows),
            "recorded_utility_count": utility_count,
            "recorded_mean_utility": utility_sum / utility_count if utility_count else None,
        }
    result = {
        "api_calls": 0,
        "candidate_code_executed": False,
        "inventory_files_verified": len(inventory["files"]),
        "formal_actor_branches": sum(item["branches"] for item in summary.values()),
        "saved_check_vectors_recomputed": vector_rows,
        "phases": summary,
        "scope": "saved-vector and metric reanalysis; no candidate-code replay",
    }
    output = package / "audit/safe_reanalysis.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return result
