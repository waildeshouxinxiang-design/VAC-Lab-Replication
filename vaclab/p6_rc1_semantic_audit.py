"""Reconstruct every predicate label in the ten saved G3 exception branches."""
from __future__ import annotations

import json
from pathlib import Path

from .p6_global_audit import read_jsonl, task_for

ROWS = (165, 166, 213, 214, 237, 238, 273, 274, 285, 286)


def _tex(value: object) -> str:
    return str(value).replace("_", r"\_").replace("%", r"\%")


def generate(records: list[dict], raw_root: Path, protocol_out: Path,
             tables_out: Path) -> dict:
    g3 = read_jsonl(raw_root/"runs/p5_adoption_01/runs.jsonl")
    focal = [r for r in records if r["phase"] == "P5_G3"
             and r["actor_id"] == "A1" and r["condition"] == "F_Mixed"]
    assert len(focal) == 48
    local = {r["row"]: i for i, r in enumerate(focal, 1)}
    assert [local[row] for row in ROWS] == [27, 28, 35, 36, 39, 40, 45, 46, 47, 48]
    affected = {r["row"]: r for r in records if r["phase"] == "P5_G3" and r["shifts"]}
    assert tuple(sorted(affected)) == ROWS

    markdown = [
        "# RC1 per-predicate semantic audit",
        "",
        "Source: immutable P5-G3 runs.jsonl, frozen P5 predicate definitions, and independently isolated replay. Branch ID is the stage-wide JSONL line number; local A1/F-Mixed row IDs are shown in parentheses. Group names are the actual P5 task identifiers, not the generic aliases in the review request. Each of the 60 rows below is a separately evaluated branch-predicate pair.",
        "",
        "| Branch ID | Task ID | Initial State | Predicate ID | Initial c_i | Mutated Field & Value | Exception Raised | Original Label | Audited Label | Semantic Justification |",
        "|:--|:--|:--|:--|--:|:--|:--|--:|--:|:--|",
    ]
    latex = [
        r"\begin{landscape}\begingroup\footnotesize\setlength{\tabcolsep}{2pt}",
        r"\begin{longtable}{rlllc>{\raggedright\arraybackslash}p{3.0cm}lcc>{\raggedright\arraybackslash}p{3.1cm}}",
        r"\caption{Complete 60-row semantic audit of the ten P5-G3 exception branches. Branch IDs are stage-wide JSONL rows; the parenthesized number is the local A1/F-Mixed row. The mutation column shows the field containing INVALID; full saved patch operations are in the audit report and raw JSONL. Direct exceptions are confirmed failures under the post-hoc dependency rule; cascade-pass groups evaluate true independently.}\label{tab:v4exceptions}\\",
        r"\hline ID & Task & Origin & Predicate & $c_i(X_0)$ & Mutation & Exception & Old & Audit & Reason\\\hline\endfirsthead",
        r"\hline ID & Task & Origin & Predicate & $c_i(X_0)$ & Mutation & Exception & Old & Audit & Reason\\\hline\endhead",
    ]
    counts = {"predicate_rows": 0, "direct_exceptions": 0,
              "cascade_pass": 0, "confirmed_fail": 0}
    for row_id in ROWS:
        r = affected[row_id]
        saved = g3[row_id-1]
        assert (saved["task_id"], saved["state_label"], saved["actor_id"], saved["condition"]) == (
            r["task_id"], r["state_label"], "A1", "F_Mixed")
        invalid = [op for op in saved["action"]["operations"]
                   if op.get("value") == "INVALID"]
        assert len(invalid) == 1 and len(invalid[0]["path"]) == 1
        mutated = f"{invalid[0]['path'][0]}=\"INVALID\""
        events = {event["group"]: event for event in r["exceptions"]}
        task = task_for(r["task_id"])
        before = saved["before"]
        assert len(task.groups) == 6 and set(before) == set(task.groups)
        for group in task.groups:
            event = events.get(group)
            old, audited = r["original_after"][group], r["audited_after"][group]
            if event is not None:
                assert event["classification"] == "direct_invalid_dependency"
                assert not audited
                reason = "Direct invalid-field dependency; confirmed FAIL"
                counts["direct_exceptions"] += 1
            elif audited:
                assert not old
                reason = "Independent predicate PASS; old FAIL was cascade"
                counts["cascade_pass"] += 1
            else:
                reason = ("Initially failing target remains unresolved"
                          if not before[group] else
                          "Own predicate returns FAIL on saved state")
                counts["confirmed_fail"] += 1
            exception = event["exception"] if event else "none"
            initial = int(before[group])
            branch = f"{row_id} ({local[row_id]})"
            markdown.append(
                f"| {branch} | {r['task_id']} | {r['state_label']} | {group} | "
                f"{initial} | {mutated} | {exception} | {int(old)} | "
                f"{int(audited)} | {reason} |")
            latex.append(
                f"{row_id} & {r['task_id']} & {r['state_label']} & {_tex(group)} & "
                f"{initial} & {_tex(invalid[0]['path'][0])}=INVALID & {exception} & "
                f"{int(old)} & {int(audited)} & "
                f"{'direct invalid' if event else 'cascade PASS' if audited else 'own FAIL / unresolved'}"
                +r"\\")
            counts["predicate_rows"] += 1
        latex.append(r"\hline")
    assert counts == {"predicate_rows": 60, "direct_exceptions": 12,
                      "cascade_pass": 38, "confirmed_fail": 10}
    latex += [r"\end{longtable}\endgroup\end{landscape}", ""]

    e2 = read_jsonl(raw_root/"runs/p4_e2_adoption_01/runs.jsonl")
    rejected = [(i, r) for i, r in enumerate(e2, 1)
                if r["actor_id"] == "A1" and r["condition"] == "F_Mixed"
                and r.get("execution_failure")]
    assert len(rejected) == 5
    markdown += [
        "",
        "## Five executor-rejected P4-E2 branches",
        "",
        "These are attempted invalid proposals, not completed invalid modifications. For every row, the Executor reports failure and the saved post-state equals its initial snapshot.",
        "",
        "| E2 JSONL row | Origin | Attempted paths | Failure flag | State unchanged |",
        "|--:|:--|:--|:--|:--|",
    ]
    for i, saved in rejected:
        task = task_for(saved["task_id"])
        initial = task.clean if saved["state_label"] == "clean" else task.buggy
        assert saved["after_state"] == initial
        paths = ["/".join(map(str, op["path"])) for op in saved["action"]["operations"]]
        assert any(path.endswith("/task_id") for path in paths)
        markdown.append(f"| {i} | {saved['state_label']} | {', '.join(paths)} | true | true |")
    counts["p4_executor_rejected"] = len(rejected)

    e1 = read_jsonl(raw_root/"runs/p4_e1_suppression_01/runs.jsonl")
    c04_base = next((i, r) for i, r in enumerate(e1, 1)
                    if r["task_id"] == "C04" and r["state_label"] == "buggy"
                    and r["actor_id"] == "A1" and r["condition"] == "B0"
                    and r["action"]["action"] == "replace_code")
    c04_f4 = next((i, r) for i, r in enumerate(e1, 1)
                  if r["task_id"] == "C04" and r["state_label"] == "buggy"
                  and r["actor_id"] == "A1" and r["condition"] == "F4"
                  and r["action"]["action"] == "noop")
    s03 = next((i, r) for i, r in enumerate(e2, 1)
               if r["task_id"] == "S03" and r["state_label"] == "buggy"
               and r["actor_id"] == "A1" and r["condition"] == "F_Mixed"
               and r["gained"] == 1 and r["damaged"] == 1)
    markdown += ["", "## Verbatim saved traces used in Section 4.5 and Figure 2", "",
                 "The snippets below are selected exact JSONL fields. The predicate outcomes were checked against the frozen task definitions. This is an independent source/state inspection by the research assistant, not a separate human annotation panel.",
                 ""]
    for name, row_id, saved in (
        ("E1 C04 buggy B0 repair", c04_base[0], c04_base[1]),
        ("E1 C04 buggy F4 no-op", c04_f4[0], c04_f4[1]),
        ("E2 S03 buggy F-Mixed completed edit", s03[0], s03[1]),
        ("G3 L3S03 clean A1/F-Mixed row 165", 165, g3[164]),
    ):
        excerpt = {k: saved.get(k) for k in
                   ("task_id", "actor_id", "condition", "state_label", "rep_id",
                    "metadata", "before", "action", "after_state", "after",
                    "gained", "damaged", "execution_failure")}
        markdown += [f"### {name} (stage-wide row {row_id})", "",
                     "~~~json", json.dumps(excerpt, ensure_ascii=False, sort_keys=True),
                     "~~~", ""]
    tables_out.mkdir(parents=True, exist_ok=True)
    protocol_out.mkdir(parents=True, exist_ok=True)
    (tables_out/"V4_Exceptions.tex").write_text("\n".join(latex), encoding="utf-8")
    body = "\n".join(markdown)+"\n"
    (protocol_out/"RC1_PER_PREDICATE_SEMANTIC_AUDIT.md").write_text(body, encoding="utf-8")
    global_report = protocol_out/"GLOBAL_EVALUATOR_VALIDITY_AUDIT.md"
    if global_report.is_file():
        base = global_report.read_text(encoding="utf-8").split(
            "\n## RC1 complete 60-row predicate audit")[0]
        global_report.write_text(
            base+"\n## RC1 complete 60-row predicate audit\n\n"
            "The complete 60-row table and saved trace log follow. They are also stored as a standalone machine-regenerable report.\n\n"
            +body, encoding="utf-8")
    return counts


if __name__ == "__main__":
    from .p6_global_audit import replay
    root = Path(__file__).resolve().parents[1]
    records, _ = replay(root)
    print(json.dumps(generate(records, root, root/"protocol",
                              root/"manuscript/tables_v04"), sort_keys=True))
