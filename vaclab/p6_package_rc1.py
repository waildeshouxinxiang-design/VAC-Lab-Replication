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
                 "Title_Page.tex", "Title_Page.pdf",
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
        "Requires Python 3.11 or later. The full Windows reproduction additionally "
        "requires Tectonic with its LaTeX bundle cached or installed locally; "
        "Tectonic runs in --only-cached mode. Neither path calls model APIs. "
        "On Windows, the runner verifies the SHA-256 inventory, replays "
        "3,408 saved Actor branches through both evaluators, reconstructs the six-task G3 paired "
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
        "suspended Job Objects (vaclab/windows_sandbox.py). On Linux and macOS, "
        "python reproduce_offline.py uses the saved check vectors for deterministic "
        "trajectory and metric reanalysis without executing model-generated code. "
        "Do not invoke raw candidate-code re-execution on those hosts without an "
        "OS-level sandbox or container. The non-Windows path does not reproduce "
        "the Windows evaluator replay or PDF build.\n\n"
        "## License scope\n\n"
        "Original VAC-Lab source code, evaluators, and analysis scripts are MIT-licensed. "
        "Experimental task specifications, stimuli, and summary tables/metrics are "
        "CC-BY-4.0-licensed. Raw third-party API model responses in raw_data/runs/ "
        "are released for academic reproducibility subject to the respective model "
        "providers' terms of use. Manuscript files in manuscript/ remain under the "
        "author's copyright for journal publication. See LICENSE for boundaries.\n\n"
        "Author: Lei Wan "
        "(Department of Information Science, Nanchang University College of Science "
        "and Technology, Jiujiang, Jiangxi, China; 3946482335@qq.com).\n",
        encoding="utf-8")
    (p/"reproduce_offline.py").write_text(
        '"""Reproduce the RC1 submission from frozen records without model calls."""\n'
        "import json\nimport os\nfrom pathlib import Path\n"
        "if os.name == 'nt':\n"
        "    from vaclab.p6_submission_reproduce import verify\n"
        "else:\n"
        "    from vaclab.p6_safe_reanalysis import verify\n"
        "print(json.dumps(verify(Path(__file__).resolve().parent), "
        "ensure_ascii=False, sort_keys=True))\n",
        encoding="utf-8")
    copy(ROOT/"LICENSE", p/"LICENSE")
    copy(ROOT/"protocol/licenses/MIT.txt", p/"LICENSE-CODE")
    copy(ROOT/"protocol/licenses/CC-BY-4.0.txt", p/"LICENSE-DATA")
    if len(metadata["authors"]) != 1:
        raise ValueError("The locked citation metadata requires one author")
    author = metadata["authors"][0]
    given_name, family_name = author["name"].rsplit(" ", 1)
    (p/"CITATION.cff").write_text(
        'cff-version: 1.2.0\n'
        'message: "If you use this software or dataset, please cite it using the metadata from this file."\n'
        'title: "VAC-Lab: Replication Package for When Verifier Feedback Harms LLM-Based State Revision"\n'
        'type: software\n'
        'license: MIT\n'
        'abstract: "Replication package with original VAC-Lab code under MIT and task specifications, stimuli, and summary tables/metrics under CC-BY-4.0. Raw third-party API model responses remain subject to provider terms; manuscript files remain under the author\'s copyright. See LICENSE for file-level scope."\n'
        'authors:\n'
        '  - family-names: ' + json.dumps(family_name) + '\n'
        '    given-names: ' + json.dumps(given_name) + '\n'
        '    affiliation: ' + json.dumps(author["affiliation"]) + '\n'
        '    email: ' + json.dumps(author["email"]) + '\n'
        '    orcid: ' + json.dumps("https://orcid.org/" + author["orcid"]) + '\n'
        'repository-code: ' + json.dumps(repository_url) + '\n',
        encoding="utf-8")
    shutil.copy2(p/"CITATION.cff", ROOT/"CITATION.cff")
    hashes = {}
    for source in sorted(p.rglob("*")):
        if not source.is_file() or "__pycache__" in source.parts or source.suffix == ".pyc":
            continue
        rel = source.relative_to(p)
        if (rel.as_posix() == "REPLICATION_SHA256.json"
                or "reproduction_work" in rel.parts or "submission_work" in rel.parts):
            continue
        if rel.as_posix() in ("audit/reproduction_rc1.json",
                              "audit/reproduction_submission.json",
                              "audit/safe_reanalysis.json"):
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
                                         "audit/reproduction_submission.json",
                                         "audit/safe_reanalysis.json")):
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
