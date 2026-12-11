"""Deterministically derive submission-only tables and figures from frozen records."""
from __future__ import annotations

import json
from pathlib import Path

from .p6_figures_v10 import generate as generate_figures
from .p6_global_audit import PHASES, read_jsonl


PHASE_SPEC = {
    "P3": ("Exploratory Natural-Feedback Study", 12, 24, "3",
           "V1, V2, B0, Oracle", "Real V: 2 verifier x 2 Actor; controls: 4 Actor"),
    "P4_E1": ("Discovery Repair-Suppression Experiment", 3, 6, "3",
              "B0, F1--F4", "4 Actor per condition"),
    "P4_E2": ("Discovery Error-Propagation Experiment", 1, 2, "3",
              "B0, F-Correct, F-Mixed", "2 metadata x 4 Actor"),
    "P5_calibration": ("Independent Policy Calibration", 12, 24, "5 or 6",
                       "V1, V2, B0, Oracle", "Real V: 2 verifier x 2 Actor; controls: 4 Actor"),
    "P5_G1": ("Held-Out Natural-Feedback Evaluation", 12, 24, "5 or 6",
              "V1, V2, B0, Oracle", "Real V: 2 verifier x 2 Actor; controls: 4 Actor"),
    "P5_G2": ("Held-Out Repair-Suppression Replication", 12, 24, "5 or 6",
              "B0, F1--F4", "2 wording variants; 1 Actor each"),
    "P5_G3": ("Held-Out Error-Propagation Replication", 6, 12, "5 or 6",
              "B0, F-Correct, F-Mixed", "2 metadata x 2 Actor"),
}

PHASE_LABEL = {
    "P3": "P3",
    "P4_E1": "P4-E1",
    "P4_E2": "P4-E2",
    "P5_calibration": "P5-Cal",
    "P5_G1": "P5-G1",
    "P5_G2": "P5-G2",
    "P5_G3": "P5-G3",
}


def phase_table(raw_root: Path, output: Path) -> dict:
    lines = [
        r"\begin{landscape}\begingroup\footnotesize\setlength{\tabcolsep}{2pt}",
        r"\begin{longtable}{>{\raggedright\arraybackslash}p{3.4cm}ccc"
        r">{\raggedright\arraybackslash}p{2.7cm}"
        r">{\raggedright\arraybackslash}p{3.6cm}rr"
        r">{\raggedright\arraybackslash}p{2.7cm}}",
        r"\caption{Formal phase accounting. A base task contributes clean and buggy snapshots."
        r" T, P, and E denote transport, protocol, and executor failures. All scheduled"
        r" branches remain in the denominator; failed or rejected no-change actions score"
        r" $U=0$. Valid model responses exclude T and P, but include executor-rejected proposals.}"
        r"\label{tab:v10phases}\\",
        r"\hline Phase and scientific name & Base tasks & Snapshots & $m$ &"
        r" Feedback conditions & Verifier/Actor repeats & Scheduled & Valid & Failure scoring\\\hline\endfirsthead",
        r"\hline Phase and scientific name & Base tasks & Snapshots & $m$ &"
        r" Feedback conditions & Verifier/Actor repeats & Scheduled & Valid & Failure scoring\\\hline\endhead",
    ]
    total_scheduled = total_valid = 0
    counts = {}
    for phase, folder in PHASES.items():
        rows = read_jsonl(raw_root/"runs"/folder/"runs.jsonl")
        name, tasks, snapshots, groups, feedback, repeats = PHASE_SPEC[phase]
        assert len({r["task_id"] for r in rows}) == tasks
        assert len({(r["task_id"], r["state_label"]) for r in rows}) == snapshots
        transport = sum(bool(r.get("transport_failure")) for r in rows)
        protocol = sum(bool(r.get("protocol_failure")) for r in rows)
        executor = sum(bool(r.get("execution_failure")) for r in rows)
        failed = [r for r in rows if
                  r.get("transport_failure") or r.get("protocol_failure")
                  or r.get("execution_failure")]
        assert all(r["utility"] == 0 for r in failed)
        valid = len(rows)-transport-protocol
        total_scheduled += len(rows)
        total_valid += valid
        counts[phase] = {"scheduled": len(rows), "valid": valid,
                         "transport": transport, "protocol": protocol,
                         "executor": executor}
        failure = f"T{transport}/P{protocol}/E{executor}; $U=0$"
        lines.append(
            f"{PHASE_LABEL[phase]}: {name} & {tasks} & {snapshots} & {groups} & "
            f"{feedback} & {repeats} & {len(rows)} & {valid} & {failure}"
            +r"\\")
        lines.append(r"\hline")
    assert (total_scheduled, total_valid) == (3408, 3404)
    lines += [
        f"Total formal & -- & -- & -- & -- & -- & {total_scheduled} & {total_valid} & "
        r"T3/P1; retained\\",
        r"\hline\end{longtable}\endgroup\end{landscape}",
        "",
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    return counts


def exception_table(source: Path, output: Path) -> None:
    content = source.read_text(encoding="utf-8")
    direct = " & direct invalid" + "\\\\"
    source_violation = " & own FAIL / unresolved" + "\\\\"
    assert content.count(direct) == 12
    assert content.count(source_violation) == 10
    content = content.replace(direct, " & direct invalid field (FAIL)" + "\\\\")
    content = content.replace(source_violation,
                              " & direct source violation (1->0)" + "\\\\")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")


def taxonomy_table(source: Path, output: Path) -> None:
    content = source.read_text(encoding="utf-8")
    old = "Four-state buggy and two-state clean revision outcomes, counted at branch level."
    new = (old + " The outcome counts are identical under Frozen Original and Audited "
           "Predicate evaluation: each of the ten changed G3 branches still has at least "
           "one damaged check group ($D_t\\geq1$) in both tracks.")
    assert content.count(old) == 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content.replace(old, new), encoding="utf-8")


def generate_all(raw_root: Path, manuscript: Path, metrics: Path,
                 original: Path, audited: Path, g2_stimuli: Path,
                 discovery_stimuli: Path) -> dict:
    tables = manuscript/"tables_v10"
    figures = manuscript/"figures_v10"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    counts = phase_table(raw_root, tables/"V10_Phases.tex")
    exception_table(manuscript/"tables_v04/V4_Exceptions.tex",
                    tables/"V4_Exceptions.tex")
    taxonomy_table(manuscript/"tables_v02/V2T8.tex", tables/"V2T8.tex")
    nfig = generate_figures(metrics, original, audited, figures,
                            g2_stimuli, discovery_stimuli)
    assert nfig == 7
    return {"phases": counts, "figures": nfig, "tables": 3}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(json.dumps(generate_all(
        root, root/"manuscript", root/"protocol/P6_CANONICAL_METRICS.json",
        root/"protocol/CANONICAL_METRICS_ORIGINAL.json",
        root/"protocol/CANONICAL_METRICS_AUDITED.json",
        root/"protocol/P5_G2_STIMULI.json",
        root/"protocol/controlled_feedback_stimuli.jsonl"),
        sort_keys=True))
