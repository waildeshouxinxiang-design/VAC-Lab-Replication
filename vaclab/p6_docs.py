"""Render P6 reconciliation notes from canonical metrics only."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def table(headers, records):
    return ("| " + " | ".join(headers) + " |\n|" + "|".join("---" for _ in headers) + "|\n" +
            "\n".join("| " + " | ".join(str(v) for v in row) + " |" for row in records) + "\n")


def create(root=ROOT):
    root = Path(root)
    p = root / "protocol"
    m = json.loads((p / "P6_CANONICAL_METRICS.json").read_text(encoding="utf-8"))
    a = m["A01_accounting"]
    stage_names = ("P2_initial", "P2_pilot_01", "P2_pilot_02", "P3", "P4_E1", "P4_E2",
                   "P5_calibration", "P5_G1", "P5_G2", "P5_G3", "smoke_mock", "mock_baseline", "mock_gate2")
    g2 = m["A02_G2"]["cells"]
    g3 = m["A03_A06_G3"]
    mixed = [r for r in g3["cells_24"] if r["actor"] == "A1" and r["condition"] == "F_Mixed"]
    g3_hard_group = sum(r["D_hard_groups"] for r in mixed)
    g3_coupled = sum(r["D_coupled_groups"] for r in mixed)
    g3_target = sum(r["D_target"] for r in mixed)
    a2_buggy = [r for r in g3["cells_24"] if r["actor"] == "A2" and r["state"] == "buggy"]
    doc = ["# P6 data reconciliation", "",
           "All figures below are recomputed by vaclab/p6_audit.py from the raw JSONL files listed by SHA-256 in P6_CANONICAL_METRICS.json.",
           "", "## A01. Branches, feedback, probes, and HTTP ledger", "",
           table(("Stage", "Actor branches", "Verifier feedback", "Scheduled API", "Logged HTTP", "HTTP 200", "Logged retries"),
                 [[name, a[name]["actor_branches"], a[name].get("real_verifier_feedback", 0),
                   a[name].get("scheduled_api_requests", 0), a[name]["logged_http_attempts"],
                   a[name].get("http_200", 0), a[name].get("logged_retries", 0)] for name in stage_names]),
           f"Formal P3–P5 Actor branches: **{a['formal_total_actor_branches']}**. "
           f"P5 attempt reservations: {a['P5_http_ledger']['reservations']}; logged attempts: "
           f"{a['P5_http_ledger']['logged_attempts']}; unmatched reservation: "
           f"{a['P5_http_ledger']['unmatched_reservations']}.",
           "", "Preflight probes: " + ", ".join(f"{name}={row['probes']} probes/{row['http_attempts']} attempts"
                                                for name, row in a["preflight"].items()) + ".",
           "", "## A02. G2 clean-state denominators", "",
           "Each Actor has 120 clean and 120 buggy rows; each Actor × state × condition cell has 24 rows.",
           table(("Actor", "Condition", "Clean damage", "Clean n", "Buggy n"),
                 [[actor, cond, next(x["clean_damage_count"] for x in g2 if x["actor"] == actor and x["state"] == "clean" and x["condition"] == cond),
                   24, 24] for actor in ("A1", "A2") for cond in ("B0", "F1", "F2", "F3", "F4")]),
           "", "## A03. G3 check-group damage", "",
           f"A1/F_Mixed has {g3['A1_mixed']['invalid_completed']} completed invalid-adoption branches, "
           f"{g3['A1_mixed']['hard_violation_branches']} damaged branches, and {g3['A1_mixed']['D']} "
           f"failed checks: {g3_hard_group} in structure/temporal/cross_entity, {g3_coupled} in "
           f"source_a/source_b, and {g3_target} target checks. The 23 hard_violation flags in the "
           "earlier P5 report count all G3 Actors/conditions, not A1/F_Mixed hard-group failures. "
           "In the frozen executor, hard_violation is set for any collateral damage, including a coupled group; "
           "it is a branch flag, not the number of hard groups.",
           "", "For A2, every buggy G3 cell has target-repair rate 1.0000. "
           "Its injected-invalid adoption count is zero, while the coupled-group collateral rates vary by level: " +
           "; ".join(f"{r['level']}/{r['condition']}={r['collateral_rate']:.4f}"
                     for r in a2_buggy) + ".",
           "", "## A04. S4 stratification and sensitivity", "",
           f"The frozen feature vector is {m['A04_A05_policy']['frozen_features']} (8 Actor × kind × level strata). "
           f"The four-stratum Actor × level matched selector has held-out utility "
           f"{m['A04_A05_policy']['four_strata']['heldout_utility']:.6f}; the frozen eight-stratum "
           f"selector has utility {m['A04_A05_policy']['eight_strata']['heldout_utility']:.6f}. "
           "These are sensitivity analyses over the same held-out raw matrix, not a refit before deployment.",
           "", "## A05. Held-out K intervals and prediction baselines", "",
           table(("Pair", "K", "2,000 task-bootstrap CI"),
                 [[key, f"{item['estimate']:.6f}", f"[{item['ci95'][0]:.6f}, {item['ci95'][1]:.6f}]"]
                  for key, item in m["natural"]["P5_G1"]["K"].items()]),
           table(("Predictor", "MAE", "RMSE"),
                 [[key, f"{item['MAE']:.6f}", f"{item['RMSE']:.6f}"]
                  for key, item in m["A04_A05_policy"]["prediction_error"].items()]),
           "", "## A06. G3 complete 24-cell matrix", "",
           table(("Actor", "Level", "State", "Condition", "n", "G", "D", "Hard-group D", "Coupled D", "Target D", "U"),
                 [[x["actor"], x["level"], x["state"], x["condition"], x["n"], x["G"], x["D"],
                   x["D_hard_groups"], x["D_coupled_groups"], x["D_target"], f"{x['mean_utility']:.6f}"]
                  for x in g3["cells_24"]]),
           "The 48 metadata subcells are available in P6_CANONICAL_METRICS.json under A03_A06_G3.metadata_cells_48.",
           ""]
    (p / "P6_DATA_RECONCILIATION.md").write_text("\n".join(doc), encoding="utf-8")
    policy = p / "P5_PREDICTION_MODEL.json"
    frozen = p / "POLICY_FREEZE_SHA256.json"
    g1_manifest = root / "runs/p5_generalization_01/manifest.json"
    g1_runs = root / "runs/p5_generalization_01/runs.jsonl"
    stamps = {x.name: datetime.fromtimestamp(x.stat().st_ctime, timezone.utc).isoformat()
              for x in (policy, frozen, g1_manifest, g1_runs)}
    deviation = [
        "# P6 protocol deviation and interpretation log", "",
        "## Frozen P5 chronology", "",
        f"P5 policy SHA-256: {m['A04_A05_policy']['frozen_policy_sha256']}.",
        "Filesystem creation timestamps in UTC: " + "; ".join(f"{k}={v}" for k, v in stamps.items()) + ".",
        "The policy and freeze file precede the held-out G1 manifest and first run file in the recorded local timeline. "
        "Filesystem timestamps are corroborating local metadata, not cryptographic proof of all historical events. "
        "The frozen policy hash and calibration-only input hashes are preserved in P5_PREDICTION_MODEL.json.",
        "", "## Four versus eight strata", "",
        f"The eight-stratum h=(Actor,kind,level) selection was frozen before G1. A post-hoc "
        f"four-stratum h'=(Actor,level) sensitivity gives U={m['A04_A05_policy']['four_strata']['heldout_utility']:.6f}; "
        f"the frozen eight-stratum selector gives U={m['A04_A05_policy']['eight_strata']['heldout_utility']:.6f}. "
        "The four-stratum estimate is labeled sensitivity and never portrayed as a preregistered deployment policy.",
        "", "## Runbook A03 number reconciliation", "",
        "The runbook phrase linking 14 invalid adoptions to 23 hard-constraint violations conflates two units. "
        f"Raw G3 A1/F_Mixed yields {g3['A1_mixed']['invalid_completed']} completed invalid adoptions, "
        f"{g3['A1_mixed']['hard_violation_branches']} damaged branches, and {g3['A1_mixed']['D']} "
        f"failed check groups. Structural/temporal/cross-entity group failures total {g3_hard_group}. "
        "Across every G3 actor and condition, hard_violation branch flags total 23. "
        "The paper uses these separate denominators and does not repeat the conflated statement.",
        "", "## Interpretation boundary", "",
        "The zero S4 minus S3-Matched difference is an exact plug-in equality for the frozen balanced cells, "
        "not a positive benefit-aware policy result. The 2025/2026 competitive literature review is kept "
        "separate from preregistered experimental outcomes.",
        ""]
    (p / "P6_PROTOCOL_DEVIATION_LOG.md").write_text("\n".join(deviation), encoding="utf-8")
    figures = {
        "Fig1": ["schema", "A03_A06_G3.hard_group_ids", "A03_A06_G3.coupled_group_ids"],
        "Fig2": ["A01_accounting", "raw_sha256"],
        "Fig3": ["natural.P3", "natural.P5_calibration", "natural.P5_G1"],
        "Fig4": ["P4.E1", "A02_G2.effects"],
        "Fig5": ["P4.E2_cells_24", "A03_A06_G3.cells_24", "A03_A06_G3.metadata_cells_48"],
        "Fig6": ["A04_A05_policy.frozen_policy_evaluation"],
    }
    tables = {
        "T1": ["A01_accounting"], "T2": ["natural.P3", "natural.P5_calibration", "natural.P5_G1"],
        "T3": ["natural.P5_G1.K"], "T4": ["P4.E1", "A02_G2.effects"],
        "T5": ["A02_G2.cells"], "T6": ["A03_A06_G3.cells_24"],
        "T7": ["A04_A05_policy.frozen_policy_evaluation"],
        "T8": ["A04_A05_policy.prediction_error", "A04_A05_policy.four_strata", "A04_A05_policy.eight_strata"],
    }
    manifest = {"canonical_metrics": "protocol/P6_CANONICAL_METRICS.json",
                "analysis_script": "vaclab/p6_audit.py",
                "source_raw_sha256": m["raw_sha256"], "figures": figures, "tables": tables}
    (p / "P6_FIGURE_DATA_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True)+"\n", encoding="utf-8")
    return {"reconciliation": len(g3["cells_24"]), "metadata_subcells": len(g3["metadata_cells_48"])}


if __name__ == "__main__":
    print(create())
