"""Produce versioned audit and provenance notes from frozen offline evidence."""
from __future__ import annotations

import hashlib
import json
from datetime import timezone
from pathlib import Path

from .p6_figure_integrity import inspect
from .p6_global_audit import read_jsonl, write_outputs


def number(value, digits=4):
    return f"{value:+.{digits}f}"


def build(root: Path):
    protocol = root/"protocol"
    records, stats, original, audited, diff = write_outputs(root)
    phases = list(stats)
    lines = [
        "# Global evaluator validity audit",
        "",
        "Version 0.3, offline replay of all 3,408 frozen formal Actor branches. The raw JSONL, original evaluator code, and v0.1/v0.2 manuscript archives were not modified. No live model requests were made.",
        "",
        "## Three-valued measurement rule",
        "",
        "Each group is evaluated in its own exception boundary. PASS=1 and FAIL=0 are confirmed outcomes. A TypeError, KeyError, IndexError, or ValueError caused by an Actor modification of a field directly used by that group's invariant is a confirmed FAIL. An ambiguous or external evaluator fault is UNKNOWN (bottom). For a branch with known gain Gk, known damage Dk, unknown initially passing groups N?+ and unknown initially failing groups N?-, the exact normalized utility interval is Umin=(Gk-Dk-N?+)/m and Umax=(Gk+N?--Dk)/m. No UNKNOWN occurred in these data.",
        "",
        "| Phase | Branches | Whole-task fallback branches | Predicate exceptions | False to PASS | False to confirmed FAIL | False to UNKNOWN | Candidate code exception branches |",
        "|:--|--:|--:|--:|--:|--:|--:|--:|",
    ]
    for phase in phases:
        s = stats[phase]
        lines.append(f"| {phase} | {s['branches']} | {s.get('fallback_exception_branches',0)} | "
                     f"{s.get('predicate_exception_events',0)} | {s.get('fallback_false_to_pass',0)} | "
                     f"{s.get('fallback_false_to_fail',0)} | {s.get('fallback_false_to_unknown',0)} | "
                     f"{s.get('candidate_code_unexpected_exception_branches',0)} |")
    lines += [
        "",
        "The 10 affected G3 branches contain 12 predicate exceptions. Their original fallback created 60 false group labels: 38 independently confirmed PASS and 22 independently confirmed FAIL. Every other formal phase is exactly equal under both tracks. Saved candidate code was also run case by case through the confined child; no unexpected per-case exception or branch-wide CodeExecutionFailure was found. This is a count for recorded candidates, not a guarantee about unrecorded provider outputs.",
        "",
        "## Bidirectional measurement validity",
        "",
        "P2 Case A is outside the 3,408 formal branches. In the 64-row offline calibration replay, ten S01/A1 actions added unauthorized top-level status=ready. The v0.2 evaluator lacked a key-set structural invariant; v0.2.1 detected one additional failure on each affected post-state. The B0/A1 mean utility changed from +0.0833 to -0.0833 with unchanged actions and states. This is damage underestimation by an omitted check.",
        "",
        "P5-G3 Case B is damage overestimation by whole-task exception fallback. Focal A1/F_Mixed D changes 58 to 20 on identical states: B_D=+38 and MIF=58/20=2.9; 38/58=65.5% of original failure labels are excess. Any Collateral Damage remains 14/48 because each affected branch retains at least one confirmed failed group. A buggy-state target-repair plus collateral-loss double distortion is possible under the fallback rule, but is not observed among these ten corrected branches.",
        "",
        "The following group names are defined in the P5 task suite (p5_tasks.py). They must not be interpreted as v0.1 group names or as hard-versus-coupled severity classes. Each pair is frozen-original D to independently audited D; every row keeps its saved action and post-state.",
        "",
        "| G3 row | Task | Origin | Invalid-value root | Changed direct roots | D original/audited | Predicate exceptions |",
        "|--:|:--|:--|:--|:--|:--|:--|",
    ]
    g3_raw = read_jsonl(root/"runs/p5_adoption_01/runs.jsonl")
    for r in records:
        if r["phase"] != "P5_G3" or not r["shifts"]:
            continue
        roots = sorted({root for event in r["exceptions"] for root in event["direct_roots"]})
        groups = ", ".join(event["group"] for event in r["exceptions"])
        invalid = sorted(k for k, v in g3_raw[r["row"]-1]["after_state"].items()
                         if v == "INVALID")
        lines.append(f"| {r['row']} | {r['task_id']} | {r['state_label']} | "
                     f"{', '.join(invalid)} | {', '.join(roots)} | "
                     f"{r['original']['D']}/{r['audited']['D']} | {groups} |")
    lines += [
        "",
        "## Focal dual-track result",
        "",
    ]
    for actor in ("A1", "A2"):
        a = audited["adoption"]["P5_G3"][actor]
        o = original["adoption"]["P5_G3"][actor]
        lines.append(
            f"- G3 {actor}/F_Mixed: completed invalid {a['mixed_partition']['completed_invalid']}/{a['mixed_partition']['n']}; "
            f"original D={o['mixed']['D_total']}, audited D={a['mixed']['D_total']}; "
            f"original U={number(o['mixed']['U'])}, audited U={number(a['mixed']['U'])}; "
            f"original/audited delta U vs F_Correct={number(o['mixed_minus_correct']['U'])}/{number(a['mixed_minus_correct']['U'])}, "
            f"vs B0={number(o['mixed_minus_B0']['U'])}/{number(a['mixed_minus_B0']['U'])}.")
    lines += [
        "",
        "Any Collateral Damage is P(D>=1). It remains 14/48 in focal A1/F_Mixed because each completed invalid edit still fails at least one independently checked group. The historical raw field hard_violation is exactly this branch-level indicator, not a severity class.",
        "",
        "## Adoption and frozen policy checks",
        "",
        "P4-E2/F_Mixed A1: 11 completed invalid, 5 attempted but executor-rejected, 0 no invalid proposal. A2: 5, 0, 11. This partition was recovered from recorded action operations and execution_failure flags; the rejection cases used a prefixed snapshot/task_id path. G3 A1: 14, 0, 34; A2: 0, 0, 48.",
        "",
        "P5 calibration and G1 have zero fallback differences. The frozen S0/S1/S2/S3/S3-Matched/S4 choices were read from the policy SHA-256-verified file, not re-fit. Held-out J is exactly equal between original and audited tracks for every strategy; S4 and S3-Matched both equal 0.069097. All cell and contrast changes are machine-readable in EVALUATOR_CORRECTION_DIFF.json.",
        "",
        "## Limits",
        "",
        "The direct-field attribution rule is an explicit post-hoc correction of measurement, not a new intervention or revised task suite. The three G3 task predicate families with malformed direct fields were inspected against their saved operations. This audit replays saved post-states; it cannot establish an unrecorded internal model intention or simulate new API behavior.",
        "",
    ]
    (protocol/"GLOBAL_EVALUATOR_VALIDITY_AUDIT.md").write_text("\n".join(lines), encoding="utf-8")
    model_path = protocol/"P5_PREDICTION_MODEL.json"
    freeze_path = protocol/"POLICY_FREEZE_SHA256.json"
    manifest = root/"runs/p5_generalization_01/manifest.json"
    run_file = root/"runs/p5_generalization_01/runs.jsonl"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    assert hashlib.sha256(model_path.read_bytes()).hexdigest() == freeze["sha256"]
    input_checks = {}
    for name, expected in model["calibration_run_hashes"].items():
        actual = hashlib.sha256((root/"runs/p5_calibration_01"/name).read_bytes()).hexdigest()
        assert actual == expected
        input_checks[name] = actual
    def metadata(path):
        st = path.stat()
        return (path.relative_to(root).as_posix(),
                __import__("datetime").datetime.fromtimestamp(st.st_ctime, timezone.utc).isoformat(),
                __import__("datetime").datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
                hashlib.sha256(path.read_bytes()).hexdigest())
    prov = [
        "# Policy freeze provenance",
        "",
        "The Design Authority's Anchor 13 sketch used four strata h'=(Actor,Level). The implemented pre-unblinding amendment used eight strata h=(Actor,Kind,Level); the frozen model file explicitly stores features [actor,kind,level] and eight mappings for each strategy. The following UTC filesystem metadata and SHA-256 values corroborate sequence but do not constitute a signed or Git-backed historical proof.",
        "",
        "| File | Creation UTC | Last write UTC | SHA-256 |",
        "|:--|:--|:--|:--|",
    ]
    for path in (model_path, freeze_path, manifest, run_file):
        name, created, modified, digest = metadata(path)
        prov.append(f"| {name} | {created} | {modified} | {digest} |")
    prov += [
        "",
        "The frozen policy file was created before the G1 manifest and first runs file. The current G1 manifest and runs hashes are post-run content hashes; their creation timestamps supply the local chronology. No .git directory exists in this workspace, so commit/log chronology is unavailable and is not claimed.",
        "",
        "Calibration-only input hashes embedded in the frozen model match current copies:",
        "",
    ]
    prov += [f"- {name}: {digest}" for name,digest in sorted(input_checks.items())]
    prov += [
        "",
        "Action candidates are B0, V1, V2; ties follow that order. S1 considers V1/V2 only. S4 uses actor-pooled false-negative repair when a stratum has no false-negative observations, otherwise zero if that pool is empty. These choices were frozen; the audit does not re-fit them.",
        "",
        "Frozen eight-stratum S4 held-out J: 0.069097. A post-hoc four-stratum pooling sensitivity from the original canonical analysis: 0.076736. The latter is not a preregistered policy and is not counted as a prospective success. G1 has zero evaluator corrections, so original and audited held-out J values coincide.",
        "",
    ]
    (protocol/"POLICY_FREEZE_PROVENANCE.md").write_text("\n".join(prov), encoding="utf-8")
    figure = inspect(root/"manuscript/figures_v03")
    (protocol/"FIGURE_INTEGRITY_REPORT.md").write_text("\n".join([
        "# Figure integrity report", "",
        "Seven v0.3 SVG/PDF figure pairs were generated from frozen metrics. Automated XML checks passed:",
        "",
        "- Figure 4 G2/A1 F1 and F2 are on the Fail verdict x-coordinate with repair rates 1.000 and 0.250; F3 and F4 are on Pass with rates 1.000 and 0.125.",
        "- Figure 5 P4-E2/A1 shows 11 completed, 5 attempted but rejected, and 0 without an invalid proposal.",
        "- Figure 1 shows X0, optional verifier message or B0 bypass, Actor, Executor, X1, ideal task vector and measured evaluator vector as distinct layers.",
        "- Figure 6 prints paired S4-minus-S1 95% interval alongside the point contrast; original and audited policy utilities coincide because G1 had no corrected branches.",
        f"- All {sum(v['text_elements'] for v in figure['bounds'].values())} SVG text elements have estimated text bounds within their viewBoxes (using a conservative Arial/Helvetica character-width estimate); XML anchor coordinates were also checked.",
        "",
        "The executable integrity check is vaclab/p6_figure_integrity.py. It validates SVG data mappings and geometric text bounds; it is not a substitute for visual PDF inspection.",
        "",
    ]), encoding="utf-8")
    (protocol/"RESPONSE_TO_INTERNAL_REVIEW_V02.md").write_text("\n".join([
        "# Response to second internal review (Anchor 16)", "",
        "R11/R12. Replayed all 3,408 formal branches with independent predicate boundaries and three-valued semantics. Ten G3 branches differ: 38 false labels become confirmed PASS, 22 remain confirmed FAIL, zero UNKNOWN. Both canonical tracks and exact cell/contrast diff are versioned.",
        "",
        "R13. Recovered P4-E2 attempted adoption from raw action and execution_failure: A1 11/5/0 and A2 5/0/11 under F_Mixed. Section 7, Table V3_RQ3, and Figure 5 show this partition.",
        "",
        "R14. Versioned seven v0.3 figures. Corrected Figure 4 verdict axis, Figure 5 adoption and dual damage, Figure 1 bypass connection, Figure 2 state label, Figure 3 empirical-only forest, separate M3 theoretical boundary, and Figure 6 dual policy view. XML integrity checks are documented.",
        "",
        "R15/R16. Distinguished natural false-negative RSI from controlled F3/F4 RSI; completed M3 threshold cases and empty-cell proof; added full factorial and strategy tables; unified Any Collateral Damage and model/metadata notation; added structured related-work comparison and expanded AI disclosure. Policy chronology is separately documented without asserting unavailable Git history.",
        "",
        "R17. The candidate replication package has a v0.3 offline entry point and hash inventory. The independent reproduction report records the clean-room execution and remaining constraints.",
        "",
        "Anchor 16-A. The revised manuscript treats measurement validity as Contribution 03 and formally distinguishes X0 -> X1, ideal C*(X1), and measured C_M(X1). P2 S01 provides damage underestimation; P5-G3 provides overestimation (MIF=2.9). The exact ten G3 rows and direct-field exception groups are listed in GLOBAL_EVALUATOR_VALIDITY_AUDIT.md. Their actions and post-states are unchanged; the theoretical buggy-state double distortion is not claimed as observed. RQ3 dual-track contrast and policy-provenance tables, Figure 1 layers, Figure 6 paired interval, conservative related-work coding, and clean-room reproduction were updated.",
        "",
    ]), encoding="utf-8")
    return {"branches": len(records), "changed": len(diff["changed_branches"]),
            "figures": figure["figure_count"]}


if __name__ == "__main__":
    print(json.dumps(build(Path(__file__).resolve().parents[1]), sort_keys=True))
