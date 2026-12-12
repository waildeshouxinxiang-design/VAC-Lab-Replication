"""Build and independently verify a flat LaTeX submission-source ZIP."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE"
ZIP = ROOT/"EMSE_SUBMISSION_SOURCE.zip"
STAGE = ROOT/"EMSE_SUBMISSION_SOURCE"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def child_env() -> dict[str, str]:
    env = {key: value for key, value in os.environ.items()
           if key not in ("OPENAI_API_KEY", "DEEPSEEK_API_KEY")}
    env["SOURCE_DATE_EPOCH"] = "1796947200"
    if os.name == "nt" and not env.get("FONTCONFIG_FILE"):
        compiler = shutil.which("tectonic")
        if compiler:
            bundled = (Path(compiler).resolve().parents[1] / "poppler" / "Library"
                       / "etc" / "fonts" / "fonts.conf")
            if bundled.is_file():
                env["FONTCONFIG_FILE"] = str(bundled)
    return env


def compile_tex(folder: Path) -> Path:
    tectonic = shutil.which("tectonic")
    if not tectonic:
        raise RuntimeError("Tectonic is required for the flat-source build")
    completed = subprocess.run(
        [tectonic, "--only-cached", "--keep-intermediates", f"{NAME}.tex"],
        cwd=folder, capture_output=True, text=True, encoding="utf-8",
        errors="replace", env=child_env(), timeout=180)
    if completed.returncode:
        raise RuntimeError(completed.stdout[-4000:]+completed.stderr[-4000:])
    pdf = folder/f"{NAME}.pdf"
    assert pdf.is_file() and pdf.stat().st_size > 100000
    return pdf


def references(tex: str) -> tuple[list[str], list[str]]:
    tables = re.findall(r"\\input\{([^}]+)\}", tex)
    figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
    assert tables and figures and len(set(figures)) == 7
    return sorted(set(tables)), sorted(set(figures))


def build() -> dict:
    manuscript = ROOT/"manuscript"
    tex = (manuscript/f"{NAME}.tex").read_text(encoding="utf-8")
    tables, figures = references(tex)
    STAGE.mkdir(parents=True, exist_ok=True)
    filenames = {}
    for rel in tables+figures:
        path = Path(rel)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe TeX asset path: {rel}")
        source = manuscript/path
        if not source.is_file():
            raise FileNotFoundError(source)
        if path.name in filenames and digest(source) != digest(filenames[path.name]):
            raise ValueError(f"Flat-name collision: {path.name}")
        filenames[path.name] = source
        tex = tex.replace("{"+rel+"}", "{"+path.name+"}")
    for name, source in filenames.items():
        shutil.copy2(source, STAGE/name)
    (STAGE/f"{NAME}.tex").write_text(tex, encoding="utf-8")
    shutil.copy2(manuscript/"references.bib", STAGE/"references.bib")
    for name in ("Title_Page.tex", "Title_Page.pdf"):
        shutil.copy2(manuscript/name, STAGE/name)
    assert all((STAGE/name).is_file() for name in filenames)
    assert not re.search(r"\\(?:input|includegraphics)(?:\[[^]]*\])?\{[^}]*[/\\]", tex)
    # Generate the bibliography, then compile once more from the same clean
    # auxiliary-file state a fresh extraction will have. Stale .aux/.out data
    # can change first-run layout even when the TeX source is identical.
    for suffix in (".aux", ".out", ".bbl", ".pdf"):
        (STAGE/f"{NAME}{suffix}").unlink(missing_ok=True)
    compile_tex(STAGE)
    for suffix in (".aux", ".out", ".pdf"):
        (STAGE/f"{NAME}{suffix}").unlink(missing_ok=True)
    pdf = compile_tex(STAGE)
    bbl = STAGE/f"{NAME}.bbl"
    assert bbl.is_file() and bbl.stat().st_size > 100
    members = [STAGE/f"{NAME}.tex", STAGE/"references.bib", bbl,
               STAGE/"Title_Page.tex", STAGE/"Title_Page.pdf"]
    members += [STAGE/name for name in sorted(filenames)]
    assert len({p.name for p in members}) == len(members)
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as archive:
        for source in members:
            archive.write(source, arcname=source.name)
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert all("/" not in n and "\\" not in n for n in names)
    return {"zip": str(ZIP), "entries": len(members), "tables": len(tables),
            "figures": len(figures), "bbl_included": True,
            "stage_pdf_sha256": digest(pdf), "zip_sha256": digest(ZIP)}


def image_hashes(pdf: Path, folder: Path, label: str) -> list[str]:
    renderer = shutil.which("pdftoppm")
    if not renderer:
        raise RuntimeError("Poppler pdftoppm is required for layout comparison")
    prefix = folder/label
    completed = subprocess.run(
        [renderer, "-r", "72", "-png", str(pdf), str(prefix)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=child_env(), timeout=180)
    if completed.returncode:
        raise RuntimeError(completed.stderr[-2000:])
    images = sorted(folder.glob(label+"-*.png"))
    assert images
    return [digest(path) for path in images]


def verify_clean(zip_path: Path, target: Path, reference_pdf: Path) -> dict:
    if target.exists():
        raise FileExistsError(f"Clean extraction target already exists: {target}")
    target.mkdir(parents=True)
    with zipfile.ZipFile(zip_path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert names and len(set(names)) == len(names)
        assert all("/" not in n and "\\" not in n for n in names)
        archive.extractall(target)
    source = (target/f"{NAME}.tex").read_text(encoding="utf-8")
    tables, figures = references(source)
    assert all((target/p).is_file() for p in tables+figures)
    assert (target/"references.bib").is_file()
    assert (target/f"{NAME}.bbl").is_file()
    assert (target/"Title_Page.tex").is_file()
    assert (target/"Title_Page.pdf").is_file()
    title_reference = reference_pdf.parent/"Title_Page.pdf"
    if digest(target/"Title_Page.pdf") != digest(title_reference):
        raise AssertionError("Packaged title-page PDF differs from the manuscript PDF")
    compiler = shutil.which("tectonic")
    if not compiler:
        raise RuntimeError("Tectonic is required for the title-page verification")
    title = subprocess.run([compiler, "--only-cached", "Title_Page.tex"], cwd=target,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=child_env(), timeout=180)
    if title.returncode:
        raise RuntimeError(title.stdout[-4000:] + title.stderr[-4000:])
    title_exact = digest(target/"Title_Page.pdf") == digest(title_reference)
    if not title_exact:
        raise AssertionError("Title-page PDF differs from the manuscript PDF")
    pdf = compile_tex(target)
    byte_exact = digest(pdf) == digest(reference_pdf)
    if byte_exact:
        layout_exact = True
    else:
        renders = target/"render_comparison"
        renders.mkdir()
        layout_exact = (image_hashes(pdf, renders, "flat")
                        == image_hashes(reference_pdf, renders, "reference"))
    if not layout_exact:
        raise AssertionError("Flat submission PDF layout differs from the main PDF")
    result = {"api_calls": 0, "zip_entries": len(names),
              "all_zip_entries_flat": True, "tables_resolved": len(tables),
              "figures_resolved": len(figures), "bbl_present": True,
              "pdf_byte_exact": byte_exact, "pdf_layout_exact": layout_exact,
              "pdf_sha256": digest(pdf), "title_page_pdf_exact": title_exact}
    (target/"FLAT_SOURCE_VERIFICATION.json").write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)+"\n",
        encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, sort_keys=True))
