"""Clean-room, network-free v0.3 reproduction from the candidate package."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from vaclab.p6_global_audit import write_outputs
from vaclab.p6_figures_v03 import generate as generate_figures
from vaclab.p6_tables_v03 import generate as generate_tables
from vaclab.p6_manuscript_v03 import build as build_manuscript
from vaclab.p6_figure_integrity import inspect as inspect_figures
from vaclab.p6_numeric_integrity import inspect as inspect_numbers


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reproduce(package: Path):
    package = package.resolve()
    expected = json.loads((package/"audit/SHA256.json").read_text(encoding="utf-8"))
    mismatch = [name for name, sha in expected.items()
                if not (package/name).is_file() or digest(package/name) != sha]
    if mismatch:
        raise AssertionError(f"Package SHA-256 mismatch: {mismatch[:10]}")
    work = package/"audit/reproduction_work"
    (work/"protocol").mkdir(parents=True, exist_ok=True)
    (work/"manuscript/tables_v02").mkdir(parents=True, exist_ok=True)
    for name in ("ACR_R2_MANUSCRIPT_v0.2.tex", "references.bib"):
        shutil.copy2(package/"manuscript"/name, work/"manuscript"/name)
    for source in (package/"manuscript/tables_v02").glob("*.tex"):
        shutil.copy2(source, work/"manuscript/tables_v02"/source.name)
    records, stats, original, audited, correction = write_outputs(
        package/"raw_data", work/"protocol")
    for name in ("CANONICAL_METRICS_ORIGINAL.json", "CANONICAL_METRICS_AUDITED.json"):
        assert digest(work/"protocol"/name) == digest(package/"canonical_metrics"/name), name
    nfig = generate_figures(
        package/"canonical_metrics/P6_CANONICAL_METRICS.json",
        work/"protocol/CANONICAL_METRICS_ORIGINAL.json",
        work/"protocol/CANONICAL_METRICS_AUDITED.json",
        work/"manuscript/figures_v03",
        package/"stimuli/P5_G2_STIMULI.json",
        package/"stimuli/controlled_feedback_stimuli.jsonl")
    ntab = generate_tables(
        work/"protocol/CANONICAL_METRICS_ORIGINAL.json",
        work/"protocol/CANONICAL_METRICS_AUDITED.json",
        work/"manuscript/tables_v03",
        package/"protocols/POLICY_FREEZE_PROVENANCE.md")
    integrity = inspect_figures(work/"manuscript/figures_v03")
    build_manuscript(work)
    for folder in ("figures_v03", "tables_v03"):
        for source in (work/"manuscript"/folder).iterdir():
            assert digest(source) == digest(package/"manuscript"/folder/source.name), source.name
    for name in ("ACR_R2_MANUSCRIPT_v0.3.tex", "references_v03.bib"):
        assert digest(work/"manuscript"/name) == digest(package/"manuscript"/name), name
    tex = (work/"manuscript/ACR_R2_MANUSCRIPT_v0.3.tex").read_text(encoding="utf-8")
    # Primary text claims are independently reconstructed from the audit metrics.
    a1 = audited["adoption"]["P5_G3"]["A1"]
    assert f"{original['adoption']['P5_G3']['A1']['mixed']['D_total']} damaged groups" in tex
    assert f"{a1['mixed']['D_total']} damaged groups" in tex
    assert "11 completed it, five proposed it" in tex
    assert "0.0691" in tex and "0.0872" in tex
    assert "3,408" in tex and "83.33" in tex and "12.50" in tex
    assert len(records) == 3408 and len(correction["changed_branches"]) == 10
    numeric = inspect_numbers(
        work/"manuscript/ACR_R2_MANUSCRIPT_v0.3.tex",
        [package/"canonical_metrics/P6_CANONICAL_METRICS.json",
         work/"protocol/CANONICAL_METRICS_ORIGINAL.json",
         work/"protocol/CANONICAL_METRICS_AUDITED.json"])
    compiler = shutil.which("tectonic")
    if compiler is None:
        raise RuntimeError("Tectonic compiler is required for the PDF reproduction gate")
    completed = subprocess.run(
        [compiler, "ACR_R2_MANUSCRIPT_v0.3.tex"],
        cwd=work/"manuscript", capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=180)
    if completed.returncode:
        raise RuntimeError(completed.stdout[-4000:]+completed.stderr[-4000:])
    pdf = work/"manuscript/ACR_R2_MANUSCRIPT_v0.3.pdf"
    assert pdf.is_file() and pdf.stat().st_size > 100000
    result = {
        "package_hashes_verified": len(expected),
        "branches_replayed": len(records),
        "changed_branches": len(correction["changed_branches"]),
        "canonical_dual_track_exact_match": True,
        "figures_regenerated": nfig,
        "tables_regenerated": ntab,
        "svg_integrity_pass": integrity["figure_count"] == 7,
        "manuscript_source_exact_match": True,
        "key_numeric_claims_verified": True,
        "numeric_literal_audit": numeric,
        "pdf_compiled": True,
        "pdf_bytes": pdf.stat().st_size,
        "api_calls": 0,
    }
    (package/"audit/reproduction_v03.json").write_text(
        json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(reproduce(Path(__file__).resolve().parent.parent), sort_keys=True))
