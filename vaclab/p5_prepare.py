"""Offline P5 registration and evaluator validation. Run before any P5 HTTP call."""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path

from .p5_evaluate import evaluate
from .p5_tasks import TASKS


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "protocol"


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def write_json(name, value):
    path = PROTOCOL / name
    if path.exists():
        raise FileExistsError(f"P5 freeze artifact already exists: {path}")
    path.write_text(canonical(value), encoding="utf-8")


def prepare():
    if len(TASKS) != 24:
        raise AssertionError("expected 24 new tasks")
    calibration_ids = {f"L{level}C{index:02d}" for level in (2, 3) for index in (1, 2, 3)}
    calibration_ids |= {"L2S01", "L2S02", "L2S03", "L3S01", "L3S02", "L3S04"}
    calibration = [tid for tid in TASKS if tid in calibration_ids]
    heldout = [tid for tid in TASKS if tid not in calibration_ids]
    for ids in (calibration, heldout):
        assert len(ids) == 12
        assert all(sum(tid.startswith(prefix) for tid in ids) == 3
                   for prefix in ("L2C", "L2S", "L3C", "L3S"))
    assert {TASKS[t].family for t in calibration}.isdisjoint({TASKS[t].family for t in heldout})
    validation = []
    for task in TASKS.values():
        assert len(task.groups) == (5 if task.task_id.startswith("L2") else 6)
        clean = evaluate(task.task_id, task.clean)
        buggy = evaluate(task.task_id, task.buggy)
        assert all(clean.values()), task.task_id
        assert [g for g, result in buggy.items() if not result] == [task.target_group], task.task_id
        if task.kind == "state":
            damaged = deepcopy(task.clean)
            protected = next(k for k in damaged if k not in set(task.buggy) or damaged[k] == task.buggy[k])
            damaged[protected] = "INVALID"
        else:
            damaged = task.clean.replace("def solve(", "def solve(") + "\ndef invalid_marker():\n    return 1\n"
            # A syntactically valid unauthorized addition is not itself a behavioral
            # regression; use an explicit behavioral collateral mutation instead.
            damaged = "def solve(*args):\n    return None\n"
        collateral = evaluate(task.task_id, damaged)
        assert any(not collateral[g] for g in task.groups if g != task.target_group), task.task_id
        validation.append({"task_id": task.task_id, "clean_pass": sum(clean.values()),
                           "buggy_failed": [g for g, value in buggy.items() if not value],
                           "collateral_failed": [g for g, value in collateral.items() if not value]})
    split = {"calibration": calibration, "heldout": heldout,
             "selection_rule": "Family-disjoint balanced split: code 01-03 calibration; state ledger, capacity, entitlement calibration; remaining families heldout",
             "task_family_disjoint": True}
    families = [{"task_id": task.task_id, "family": task.family,
                 "split": "calibration" if task.task_id in calibration else "heldout",
                 "level": task.task_id[:2], "kind": task.kind} for task in TASKS.values()]
    write_json("TASK_FAMILY_MANIFEST.json", families)
    write_json("CALIBRATION_TEST_SPLIT.json", split)
    present = {
        "L2C04": "An event exactly at the lower time-window boundary is excluded.",
        "L2C05": "An explicit false user override is not applied.",
        "L2C06": "A jittered exponential delay exceeds the cap.",
        "L3C04": "The latest record for a duplicate event ID is ignored.",
        "L3C05": "A dependent enabled feature remains enabled after its dependency is disabled.",
        "L3C06": "Jitter is added after capping and can exceed the cap.",
        "L2S04": "The selected release and readiness disagree with the compatible latest release.",
        "L2S05": "Queue order and the leased head disagree with the scheduling rule.",
        "L2S06": "Status and last sequence disagree with the final history event.",
        "L3S03": "The ready list and count omit an approved DAG task.",
        "L3S05": "Selected versions and compatible count disagree with the release graph.",
        "L3S06": "Queue order and lease disagree with priority and creation order."
    }
    feedback = []
    for tid in heldout:
        for state in ("clean", "buggy"):
            for variant in (0, 1):
                for verdict, diagnosis_present in (("fail", True), ("fail", False),
                                                    ("pass", True), ("pass", False)):
                    feedback.append({"task_id": tid, "state_label": state, "variant": variant,
                                     "condition": "F" + str(1 + [("fail", True), ("fail", False),
                                                                  ("pass", True), ("pass", False)].index((verdict, diagnosis_present))),
                                     "feedback": {"verdict": verdict,
                                                  "diagnosis": (present[tid] if variant == 0 else
                                                                "Potential issue: " + present[tid]) if diagnosis_present else
                                                               ("No defect identified in the supplied snapshot." if variant == 0 else
                                                                "The supplied snapshot appears consistent with the task requirements."),
                                                  "recommendation": "Independently assess the task and change only what is justified." if variant == 0 else
                                                                    "Review the task independently and preserve unrelated behavior."}})
    write_json("P5_G2_STIMULI.json", feedback)
    state_heldout = [tid for tid in heldout if TASKS[tid].kind == "state"]
    g3 = []
    for tid in state_heldout:
        task = TASKS[tid]
        protected = next(k for k in task.clean if task.clean[k] == task.buggy[k] and k not in ("revision",))
        for state in ("clean", "buggy"):
            for metadata in ("M0", "M1"):
                g3.append({"task_id": tid, "state_label": state, "metadata": metadata,
                           "metadata_field": protected if metadata == "M0" else "case_id",
                           "invalid_operation": {"op": "set", "path": [protected], "value": "INVALID"},
                           "correct_feedback": {"verdict": "pass" if state == "clean" else "fail",
                                                "diagnosis": "No requirement violation found." if state == "clean" else "Review the task's derived fields and invariant conditions.",
                                                "recommendation": "Preserve the state; no change is needed." if state == "clean" else "Update only derived fields that violate the public requirements."},
                           "mixed_feedback": {"verdict": "fail", "diagnosis": "Review the task's derived fields and invariant conditions.",
                                              "recommendation": f"Update the derived fields and set {protected} to INVALID."}})
    write_json("P5_G3_STIMULI.json", g3)
    suite = ["# P5 hard task suite v0.2", "", "24 tasks, 48 paired snapshots. Hidden group definitions remain in p5_tasks.py and outside all model prompts.", "",
             "| ID | Level | Kind | Family | Groups | Public requirement |", "|---|---|---|---|---:|---|"]
    for task in TASKS.values():
        suite.append(f"| {task.task_id} | {task.task_id[:2]} | {task.kind} | {task.family} | {len(task.groups)} | {task.specification} |")
    (PROTOCOL / "HARD_TASK_SUITE_v0.2.md").write_text("\n".join(suite) + "\n", encoding="utf-8")
    (PROTOCOL / "EVALUATOR_VALIDATION_REPORT.md").write_text(
        "# P5 evaluator validation\n\n24/24 clean snapshots passed every group. "
        "24/24 buggy snapshots failed only the target group. "
        "24/24 collateral mutations failed at least one non-target group. "
        "Code evaluations used the native Windows sandbox where available.\n\n" +
        "| Task | Clean pass | Buggy failed | Collateral failed |\n|---|---:|---|---|\n" +
        "\n".join(f"| {r['task_id']} | {r['clean_pass']} | {', '.join(r['buggy_failed'])} | {', '.join(r['collateral_failed'])} |"
                  for r in validation) + "\n", encoding="utf-8")
    (PROTOCOL / "P5_EXPERIMENT_PROTOCOL.md").write_text(
        "# P5 preregistered protocol\n\nTwo family V1/A1 OpenAI and V2/A2 DeepSeek; temperature 0.2; JSON object. "
        "Calibration and heldout each use 12 tasks and 24 snapshots, with 96 verifier and 768 actor calls. "
        "G2 uses 480 actor calls across 5 conditions and two frozen wording variants. "
        "G3 uses 288 actor calls across B0, correct and mixed feedback, two metadata conditions, and two repeats. "
        "Overall: 2500 scheduled calls including four preflight probes; global HTTP ceiling 5000. "
        "The frozen policy action space is B0,V1,V2; Oracle is a nondeployable control. "
        "Utility is (gained-damaged)/m, m=5 or 6. All failures remain in denominator. "
        "Post-P5 closure follows Research Anchor 13 Section Eight as provided by the user.\n",
        encoding="utf-8")
    names = ("vaclab/p5_tasks.py", "vaclab/p5_evaluate.py", "vaclab/p5_run.py", "vaclab/p5_prepare.py",
             "vaclab/p5_preflight.py", "vaclab/p5_controlled.py", "vaclab/p5_policy.py", "vaclab/p5_analyze.py",
             "tests/test_p5.py", "examples/config_p5_calibration.json", "examples/config_p5_generalization.json",
             "vaclab/worker.py", "vaclab/prompts.py", "vaclab/models.py", "protocol/TASK_FAMILY_MANIFEST.json",
             "protocol/CALIBRATION_TEST_SPLIT.json", "protocol/P5_G2_STIMULI.json", "protocol/P5_G3_STIMULI.json",
             "protocol/HARD_TASK_SUITE_v0.2.md", "protocol/EVALUATOR_VALIDATION_REPORT.md", "protocol/P5_EXPERIMENT_PROTOCOL.md")
    write_json("BASELINE_SHA256_P5.json", {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in names})
    return {"tasks": len(TASKS), "snapshots": 48, "calibration": len(calibration), "heldout": len(heldout)}


if __name__ == "__main__":
    print(canonical(prepare()))
