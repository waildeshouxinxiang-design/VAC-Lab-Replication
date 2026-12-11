"""Verify both manuscript versions from a fresh replication archive extraction."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from .p6_numeric_integrity import inspect as inspect_numbers
from .p6_flat_submission import child_env as compilation_env
from .p6_rc1_reproduce import reproduce as reproduce_rc1
from .p6_submission_assets import generate_all

NAME = "ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(package: Path) -> dict:
    package = package.resolve()
    rc1 = reproduce_rc1(package)
    work = package/"audit/submission_work/manuscript"
    work.mkdir(parents=True, exist_ok=True)
    for folder in ("tables_v02", "tables_v04"):
        target = work/folder
        target.mkdir(exist_ok=True)
        for source in (package/"manuscript"/folder).glob("*.tex"):
            shutil.copy2(source, target/source.name)
    for name in (f"{NAME}.tex", "references.bib"):
        shutil.copy2(package/"manuscript"/name, work/name)
    generated = generate_all(
        package/"raw_data", work,
        package/"canonical_metrics/P6_CANONICAL_METRICS.json",
        package/"canonical_metrics/CANONICAL_METRICS_ORIGINAL.json",
        package/"canonical_metrics/CANONICAL_METRICS_AUDITED.json",
        package/"stimuli/P5_G2_STIMULI.json",
        package/"stimuli/controlled_feedback_stimuli.jsonl")
    for folder in ("tables_v10", "figures_v10"):
        expected = package/"manuscript"/folder
        actual = work/folder
        assert {p.name for p in actual.iterdir()} == {p.name for p in expected.iterdir()}
        for source in actual.iterdir():
            assert digest(source) == digest(expected/source.name), source.name
    source = work/f"{NAME}.tex"
    assert digest(source) == digest(package/"manuscript"/source.name)
    numeric = inspect_numbers(source, [
        package/"canonical_metrics/P6_CANONICAL_METRICS.json",
        package/"canonical_metrics/CANONICAL_METRICS_ORIGINAL.json",
        package/"canonical_metrics/CANONICAL_METRICS_AUDITED.json"])
    tex = source.read_text(encoding="utf-8")
    bib = (work/"references.bib").read_text(encoding="utf-8")
    keys = set(re.findall(r"(?m)^@\w+\{([^,]+),", bib))
    cited = {key.strip() for group in re.findall(r"\\cite\{([^}]+)\}", tex)
             for key in group.split(",")}
    assert cited <= keys, sorted(cited-keys)
    assert "and others" not in bib
    assert all(fr"\textbf{{{label}:}}" in tex for label in
               ("Context", "Objective", "Method", "Results", "Conclusions"))
    assert "direct source violation (1->0)" in (work/"tables_v10/V4_Exceptions.tex").read_text(
        encoding="utf-8")
    compiler = shutil.which("tectonic")
    if not compiler:
        raise RuntimeError("Tectonic is required for the submission PDF gate")
    child_env = compilation_env()
    completed = subprocess.run(
        [compiler, "--only-cached", f"{NAME}.tex"], cwd=work,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=child_env, timeout=180)
    if completed.returncode:
        raise RuntimeError(completed.stdout[-4000:]+completed.stderr[-4000:])
    pdf = work/f"{NAME}.pdf"
    packaged_pdf = package/"manuscript"/pdf.name
    exact = digest(pdf) == digest(packaged_pdf)
    if not exact:
        raise AssertionError("Submission-candidate PDF differs from packaged PDF")
    result = {
        "api_calls": 0,
        "rc1": rc1,
        "submission": {
            "phase_scheduled": sum(x["scheduled"] for x in generated["phases"].values()),
            "phase_valid": sum(x["valid"] for x in generated["phases"].values()),
            "figures_v10_exact": True,
            "tables_v10_exact": True,
            "citation_keys_resolved": len(cited),
            "numeric_literals": numeric,
            "pdf_exact_sha256": exact,
            "pdf_bytes": pdf.stat().st_size,
        },
    }
    (package/"audit/reproduction_submission.json").write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)+"\n",
        encoding="utf-8")
    return result
