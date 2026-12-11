"""One-command, model-API-free reproduction of the RC1 submission artifacts."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from .p6_global_audit import write_outputs
from .p6_rc1_metrics import augment
from .p6_rc1_semantic_audit import generate as semantic_audit
from .p6_figures_v04 import generate as generate_figures
from .p6_rc1_tables import generate as generate_tables
from .p6_manuscript_v04 import build as build_manuscript
from .p6_figure_integrity_v04 import inspect as inspect_figures
from .p6_numeric_integrity import inspect as inspect_numbers
from .p6_flat_submission import child_env as compilation_env


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reproduce(package: Path) -> dict:
    package = package.resolve()
    inventory = json.loads((package/"REPLICATION_SHA256.json").read_text(encoding="utf-8"))
    failures = [name for name, sha in inventory["files"].items()
                if not (package/name).is_file() or digest(package/name) != sha]
    if failures:
        raise AssertionError(f"RC1 inventory mismatch: {failures[:10]}")
    work = package/"audit/reproduction_work"
    (work/"protocol").mkdir(parents=True, exist_ok=True)
    (work/"manuscript/figures_v04").mkdir(parents=True, exist_ok=True)
    (work/"manuscript/tables_v04").mkdir(parents=True, exist_ok=True)
    (work/"manuscript/tables_v02").mkdir(parents=True, exist_ok=True)
    shutil.copy2(package/"canonical_metrics/P6_CANONICAL_METRICS.json",
                 work/"protocol/P6_CANONICAL_METRICS.json")
    shutil.copy2(package/"protocols/GLOBAL_EVALUATOR_VALIDITY_AUDIT.md",
                 work/"protocol/GLOBAL_EVALUATOR_VALIDITY_AUDIT.md")
    shutil.copy2(package/"manuscript/ACR_R2_MANUSCRIPT_v0.3.tex",
                 work/"manuscript/ACR_R2_MANUSCRIPT_v0.3.tex")
    shutil.copy2(package/"manuscript/references_v04.bib",
                 work/"manuscript/references.bib")
    for source in (package/"manuscript/tables_v02").glob("*.tex"):
        shutil.copy2(source, work/"manuscript/tables_v02"/source.name)

    records, stats, original, audited, correction = write_outputs(
        package/"raw_data", work/"protocol")
    original, audited = augment(records, original, audited, work/"protocol")
    assert len(records) == 3408 and len(correction["changed_branches"]) == 10
    for name in ("CANONICAL_METRICS_ORIGINAL.json",
                 "CANONICAL_METRICS_AUDITED.json", "EVALUATOR_CORRECTION_DIFF.json"):
        assert digest(work/"protocol"/name) == digest(package/"canonical_metrics"/name), name
    figures = generate_figures(
        package/"canonical_metrics/P6_CANONICAL_METRICS.json",
        work/"protocol/CANONICAL_METRICS_ORIGINAL.json",
        work/"protocol/CANONICAL_METRICS_AUDITED.json",
        work/"manuscript/figures_v04",
        package/"stimuli/P5_G2_STIMULI.json",
        package/"stimuli/controlled_feedback_stimuli.jsonl")
    figure_check = inspect_figures(work/"manuscript/figures_v04")
    tables = generate_tables(
        work/"protocol/CANONICAL_METRICS_ORIGINAL.json",
        work/"protocol/CANONICAL_METRICS_AUDITED.json",
        work/"manuscript/tables_v04",
        package/"protocols/POLICY_FREEZE_PROVENANCE.md",
        package/"raw_data/protocol/P5_PREDICTION_MODEL.json",
        package/"canonical_metrics/P6_CANONICAL_METRICS.json")
    semantic = semantic_audit(records, package/"raw_data",
                              work/"protocol", work/"manuscript/tables_v04")
    assert semantic == {"predicate_rows": 60, "direct_exceptions": 12,
                        "cascade_pass": 38, "confirmed_fail": 10,
                        "p4_executor_rejected": 5}
    for name in ("GLOBAL_EVALUATOR_VALIDITY_AUDIT.md",
                 "RC1_PER_PREDICATE_SEMANTIC_AUDIT.md"):
        assert digest(work/"protocol"/name) == digest(package/"protocols"/name), name
    build_manuscript(work)
    for folder in ("figures_v04", "tables_v04"):
        generated = list((work/"manuscript"/folder).iterdir())
        expected = list((package/"manuscript"/folder).iterdir())
        assert {p.name for p in generated} == {p.name for p in expected}, folder
        for source in generated:
            assert digest(source) == digest(package/"manuscript"/folder/source.name), source.name
    assert digest(work/"manuscript/ACR_R2_MANUSCRIPT_v0.4-RC1.tex") == digest(
        package/"manuscript/ACR_R2_MANUSCRIPT_v0.4-RC1.tex")
    numeric = inspect_numbers(
        work/"manuscript/ACR_R2_MANUSCRIPT_v0.4-RC1.tex",
        [package/"canonical_metrics/P6_CANONICAL_METRICS.json",
         work/"protocol/CANONICAL_METRICS_ORIGINAL.json",
         work/"protocol/CANONICAL_METRICS_AUDITED.json"])
    compiler = shutil.which("tectonic")
    if compiler is None:
        raise RuntimeError("Tectonic is required to regenerate the RC1 manuscript PDF")
    child_env = compilation_env()
    completed = subprocess.run(
        [compiler, "--only-cached", "ACR_R2_MANUSCRIPT_v0.4-RC1.tex"],
        cwd=work/"manuscript", capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=child_env, timeout=180)
    if completed.returncode:
        raise RuntimeError(completed.stdout[-4000:]+completed.stderr[-4000:])
    pdf = work/"manuscript/ACR_R2_MANUSCRIPT_v0.4-RC1.pdf"
    assert pdf.is_file() and pdf.stat().st_size > 100000
    package_pdf = package/"manuscript/ACR_R2_MANUSCRIPT_v0.4-RC1.pdf"
    pdf_exact = digest(pdf) == digest(package_pdf)
    if not pdf_exact:
        raise AssertionError("Regenerated RC1 PDF differs bytewise from packaged PDF")
    result = {
        "api_calls": 0,
        "inventory_files_verified": len(inventory["files"]),
        "formal_actor_branches": len(records),
        "phase_counts": {phase: stats[phase]["branches"] for phase in stats},
        "changed_branches": len(correction["changed_branches"]),
        "paired_g3_tasks": len(audited["g3_paired"]["tasks"]),
        "paired_bootstrap_iterations": audited["g3_paired"]["iterations"],
        "semantic_audit": semantic,
        "figures_exact": figures == figure_check["figure_count"] == 7,
        "tables_exact": tables + 1 == 11,
        "manuscript_source_exact": True,
        "numeric_literals": numeric,
        "pdf_compiled_from_cache": True,
        "pdf_exact_sha256": pdf_exact,
        "pdf_bytes": pdf.stat().st_size,
    }
    (package/"audit/reproduction_rc1.json").write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)+"\n",
        encoding="utf-8")
    return result
