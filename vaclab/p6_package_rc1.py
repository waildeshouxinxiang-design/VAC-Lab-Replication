"""Create the self-contained RC1 source/data archive and verify its ZIP CRC."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT/"VAC-Lab-Replication-RC1"
ZIP = ROOT/"VAC-Lab-Replication-RC1.zip"
SECRET = re.compile(
    rb"(?:sk-proj-[A-Za-z0-9_-]{30,}|sk-[A-Za-z0-9_-]{30,}|Bearer\s+[A-Za-z0-9_-]{30,})",
    re.I)


def copy(source: Path, target: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(source)
    data = source.read_bytes()
    if SECRET.search(data):
        raise ValueError(f"Credential-like token in {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def build() -> dict:
    p = PACKAGE
    metadata = json.loads((ROOT/"protocol/author_metadata.json").read_text(encoding="utf-8"))
    repository_url = metadata.get("data_availability_url", "")
    tectonic = shutil.which("tectonic")
    if tectonic is None:
        raise RuntimeError("Tectonic is required for the manuscript verification gate")
    frozen = {
        "ACR_R2_MANUSCRIPT_v0.4-RC1.tex":
        "cd8eb715ac752a2ff1296ce09c7aaddec5f2ce7536df46f0f69ab1d0383f678f",
        "ACR_R2_MANUSCRIPT_v0.4-RC1.pdf":
        "fc2a08c2eeb4a9ace5ba7437d4b2c57e6b622701d50efa6c98a79e3a92d1ae0c",
    }
    for name, expected in frozen.items():
        assert hashlib.sha256((ROOT/"manuscript"/name).read_bytes()).hexdigest() == expected, name
    for folder in ("raw_data", "protocols", "vaclab", "stimuli", "canonical_metrics",
                   "manuscript", "environment", "tests", "audit"):
        (p/folder).mkdir(parents=True, exist_ok=True)
    for source in sorted((ROOT/"runs").rglob("*")):
        if source.is_file() and source.suffix in (".json", ".jsonl", ".csv"):
            copy(source, p/"raw_data"/source.relative_to(ROOT))
    for name in ("P5_PREDICTION_MODEL.json", "POLICY_FREEZE_SHA256.json",
                 "P5_POLICY_EVALUATION.json"):
        copy(ROOT/"protocol"/name, p/"raw_data/protocol"/name)
    for source in sorted((ROOT/"protocol").rglob("*")):
        if source.is_file() and source.name != "REPLICATION_SHA256.json":
            copy(source, p/"protocols"/source.relative_to(ROOT/"protocol"))
    for source in sorted((ROOT/"vaclab").glob("*.py")):
        copy(source, p/"vaclab"/source.name)
    for source in sorted((ROOT/"tests").glob("*.py")):
        copy(source, p/"tests"/source.name)
    for source in sorted((ROOT/"examples").glob("*.json")):
        copy(source, p/"environment"/source.name)
    for name in ("P5_G2_STIMULI.json", "P5_G3_STIMULI.json",
                 "controlled_feedback_stimuli.jsonl"):
        copy(ROOT/"protocol"/name, p/"stimuli"/name)
    for name in ("P6_CANONICAL_METRICS.json", "CANONICAL_METRICS_ORIGINAL.json",
                 "CANONICAL_METRICS_AUDITED.json", "EVALUATOR_CORRECTION_DIFF.json"):
        copy(ROOT/"protocol"/name, p/"canonical_metrics"/name)
    for name in ("ACR_R2_MANUSCRIPT_v0.3.tex",
                 "ACR_R2_MANUSCRIPT_v0.4-RC1.tex",
                 "ACR_R2_MANUSCRIPT_v0.4-RC1.pdf",
                 "ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE.tex",
                 "ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE.pdf",
                 "references.bib", "references_v04.bib"):
        copy(ROOT/"manuscript"/name, p/"manuscript"/name)
    for folder in ("tables_v02", "tables_v04", "tables_v10",
                   "figures_v04", "figures_v10"):
        for source in sorted((ROOT/"manuscript"/folder).iterdir()):
            if source.is_file():
                copy(source, p/"manuscript"/folder/source.name)
    version = subprocess.run([tectonic, "--version"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=10)
    if version.returncode:
        raise RuntimeError(version.stderr)
    (p/"environment/TOOLCHAIN.json").write_text(
        json.dumps({"python_minimum": "3.11", "tested_python": sys.version.split()[0],
                    "tectonic": version.stdout.strip(), "model_api_calls": 0},
                   indent=2)+"\n", encoding="utf-8")
    (p/"README.md").write_text(
        "# VAC-Lab RC1 and submission-candidate replication archive\n\n"
        + ("Public repository: " + repository_url + "\n\n" if repository_url else "")
        +
        "From this extracted directory, run one command:\n\n"
        "    python reproduce_offline.py\n\n"
        "Requires Python 3.11 or later and Tectonic with its LaTeX bundle cached or "
        "installed locally. The runner uses Tectonic's --only-cached mode and does not "
        "call model APIs. It verifies the SHA-256 inventory, replays 3,408 saved Actor "
        "branches through both evaluators, reconstructs the six-task G3 paired "
        "bootstrap and 60-row semantic audit, regenerates seven vector figure pairs "
        "and eleven RC1 TeX tables, derives the preserved RC1 TeX source, and compiles "
        "its PDF using the frozen RC1 bibliography. It also regenerates the new "
        "submission figures and tables and compiles the v1.0 submission-candidate "
        "PDF using the completed bibliography. Outputs are written under audit. "
        "All source, data, stimuli, and both bibliography versions are included. "
        "The separate EMSE_SUBMISSION_SOURCE.zip is a flat LaTeX upload archive. "
        "A new live model run is a distinct experiment and "
        "can differ because provider models and routing may drift.\n\n"
        "## Platform note on code sandbox replay\n\n"
        "Candidate Python code (C01-C06 and L2C01-L3C06) was originally evaluated "
        "on Windows 11 using native AppContainer zero-capability tokens and "
        "suspended Job Objects (vaclab/windows_sandbox.py). The offline runner "
        "replays saved actions and recomputes check outcomes without model API calls. "
        "On Linux and macOS, candidate-code execution falls back to a timed "
        "subprocess without Windows AppContainer kernel confinement. Cross-platform "
        "reproduction has not been independently validated for this release.\n\n"
        "## License\n\n"
        "Original source code, tests, and runtime configuration are licensed under "
        "the MIT License (LICENSE-CODE). Original research data, stimuli, metrics, "
        "manuscript, tables, figures, and documentation are licensed under Creative "
        "Commons Attribution 4.0 International (CC BY 4.0; LICENSE-DATA). The ZIP "
        "archives contain both kinds of material; each file follows its category. "
        "Third-party material retains any separate license or notice.\n",
        encoding="utf-8")
    (p/"reproduce_offline.py").write_text(
        '"""Reproduce the RC1 submission from frozen records without model calls."""\n'
        "import json\nfrom pathlib import Path\n"
        "from vaclab.p6_submission_reproduce import verify\n"
        "print(json.dumps(verify(Path(__file__).resolve().parent), "
        "ensure_ascii=False, sort_keys=True))\n",
        encoding="utf-8")
    (p/"LICENSE").write_text(
        "VAC-Lab Replication Package: dual license\n\n"
        "Copyright (c) 2026 Lei Wan.\n\n"
        "Original source code, tests, and runtime configuration: MIT License. "
        "See LICENSE-CODE.\n"
        "Original research data, stimuli, metrics, manuscript, tables, figures, "
        "and documentation: Creative Commons Attribution 4.0 International "
        "(CC BY 4.0). See LICENSE-DATA and "
        "https://creativecommons.org/licenses/by/4.0/.\n"
        "ZIP archives contain both categories; the applicable license follows "
        "each contained file. Third-party material retains any separate terms.\n",
        encoding="utf-8")
    copy(ROOT/"protocol/licenses/MIT.txt", p/"LICENSE-CODE")
    copy(ROOT/"protocol/licenses/CC-BY-4.0.txt", p/"LICENSE-DATA")
    citation_authors = "".join(
        "  - name: " + json.dumps(author["name"], ensure_ascii=False) + "\n"
        + ("    orcid: " + json.dumps("https://orcid.org/" + author["orcid"])
           + "\n" if author.get("orcid") else "")
        for author in metadata["authors"])
    (p/"CITATION.cff").write_text(
        'cff-version: 1.2.0\nmessage: "Citation metadata are for the '
        'submission candidate; confirm publication details before citation."\n'
        'title: "VAC-Lab Replication Package RC1"\ntype: software\n'
        'authors:\n' + citation_authors
        + ("repository-code: " + json.dumps(repository_url) + "\n" if repository_url else ""),
        encoding="utf-8")
    hashes = {}
    for source in sorted(p.rglob("*")):
        if not source.is_file() or "__pycache__" in source.parts or source.suffix == ".pyc":
            continue
        rel = source.relative_to(p)
        if (rel.as_posix() == "REPLICATION_SHA256.json"
                or "reproduction_work" in rel.parts or "submission_work" in rel.parts):
            continue
        if rel.as_posix() in ("audit/reproduction_rc1.json",
                              "audit/reproduction_submission.json"):
            continue
        data = source.read_bytes()
        if SECRET.search(data):
            raise ValueError(f"Credential-like token in package file {rel}")
        hashes[rel.as_posix()] = hashlib.sha256(data).hexdigest()
    (p/"REPLICATION_SHA256.json").write_text(
        json.dumps({"schema": "VAC-Lab RC1 SHA-256 inventory",
                    "files": hashes}, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as archive:
        for source in sorted(p.rglob("*")):
            if not source.is_file() or "__pycache__" in source.parts or source.suffix == ".pyc":
                continue
            rel = source.relative_to(p)
            if ("reproduction_work" in rel.parts or "submission_work" in rel.parts
                    or rel.as_posix() in ("audit/reproduction_rc1.json",
                                         "audit/reproduction_submission.json")):
                continue
            archive.write(source, arcname=f"{p.name}/{rel.as_posix()}")
    with zipfile.ZipFile(ZIP) as archive:
        broken = archive.testzip()
        if broken:
            raise AssertionError(f"ZIP CRC failed: {broken}")
        zip_count = len(archive.namelist())
    result = {"package": str(p), "zip": str(ZIP), "inventory_files": len(hashes),
              "zip_entries": zip_count, "zip_bytes": ZIP.stat().st_size,
              "zip_sha256": hashlib.sha256(ZIP.read_bytes()).hexdigest()}
    return result


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, sort_keys=True))
