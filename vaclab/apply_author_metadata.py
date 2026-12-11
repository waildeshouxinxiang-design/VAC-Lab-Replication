"""Inject human-supplied author metadata and rebuild the P7 submission files.

This command only reads local metadata and compiles archived TeX. It makes no
model requests. The v0.4-RC1 source and PDF are checked but never rewritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

from . import p6_flat_submission, p6_package_rc1

ROOT = Path(__file__).resolve().parents[1]
NAME = "ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE"
FROZEN = {
    "ACR_R2_MANUSCRIPT_v0.4-RC1.tex":
        "cd8eb715ac752a2ff1296ce09c7aaddec5f2ce7536df46f0f69ab1d0383f678f",
    "ACR_R2_MANUSCRIPT_v0.4-RC1.pdf":
        "fc2a08c2eeb4a9ace5ba7437d4b2c57e6b622701d50efa6c98a79e3a92d1ae0c",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_frozen(root: Path) -> None:
    for name, expected in FROZEN.items():
        path = root / "manuscript" / name
        if digest(path) != expected:
            raise ValueError(f"Frozen v0.4-RC1 artifact changed: {path}")


def tex_escape(value: str) -> str:
    replacements = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%",
                    "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{",
                    "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(replacements.get(char, char) for char in value)


def load_metadata(root: Path) -> dict:
    data = json.loads((root / "protocol/author_metadata.json").read_text(encoding="utf-8"))
    authors = data.get("authors")
    if not isinstance(authors, list) or not authors:
        raise ValueError("author_metadata.json requires at least one author")
    if sum(author.get("corresponding") is True for author in authors) != 1:
        raise ValueError("Exactly one corresponding author is required")
    for author in authors:
        for field in ("name", "affiliation", "email"):
            value = author.get(field)
            if not isinstance(value, str) or not value.strip() or "[" in value:
                raise ValueError(f"Missing or placeholder author {field}")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", author["email"]):
            raise ValueError(f"Invalid author email: {author['email']}")
        orcid = author.get("orcid", "")
        if orcid:
            if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-[\dX]{4}", orcid):
                raise ValueError(f"Invalid ORCID format: {orcid}")
            digits = orcid.replace("-", "")
            total = 0
            for digit in digits[:15]:
                total = (total + int(digit)) * 2
            check_digit = (12 - total % 11) % 11
            if digits[-1] != ("X" if check_digit == 10 else str(check_digit)):
                raise ValueError(f"Invalid ORCID check digit: {orcid}")
    for field in ("funding", "competing_interests", "author_contributions",
                  "data_availability_url", "data_availability_statement",
                  "ai_usage_disclosure"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"Missing metadata field: {field}")
    if data["data_availability_url"] not in data["data_availability_statement"]:
        raise ValueError("Data availability statement must contain the repository URL")
    return data


def replace_one(source: str, pattern: str, replacement: str) -> str:
    result, count = re.subn(pattern, lambda _match: replacement, source,
                            count=1, flags=re.MULTILINE | re.DOTALL)
    if count != 1:
        raise ValueError(f"Expected one TeX match for {pattern}")
    return result


def render_tex(source: str, data: dict) -> str:
    authors = data["authors"]
    author_lines = []
    for author in authors:
        affiliation_parts = author["affiliation"].split(", ")
        if len(affiliation_parts) >= 5:
            affiliation_lines = [affiliation_parts[0], affiliation_parts[1],
                                 ", ".join(affiliation_parts[2:4]),
                                 ", ".join(affiliation_parts[4:])]
        elif len(affiliation_parts) >= 3:
            affiliation_lines = [affiliation_parts[0], affiliation_parts[1],
                                 ", ".join(affiliation_parts[2:])]
        else:
            affiliation_lines = [author["affiliation"]]
        fields = [tex_escape(author["name"])] + [
            tex_escape(line) for line in affiliation_lines]
        if author["corresponding"]:
            fields.append("Corresponding author: " + r"\texttt{"
                          + tex_escape(author["email"]) + "}")
        if author.get("orcid"):
            orcid = author["orcid"]
            fields.append("ORCID: " + r"\href{https://orcid.org/" + orcid
                          + "}{" + orcid + "}")
        author_lines.append(r"\\".join(fields))
    source = replace_one(source, r"^\\author\{[^\r\n]*\}",
                         r"\author{" + r"\and ".join(author_lines) + "}")
    source = replace_one(source, r"^\\date\{[^\r\n]*\}", r"\date{}")
    before, url, after = data["data_availability_statement"].partition(
        data["data_availability_url"])
    availability = (tex_escape(before) + r"\url{" + url + "}"
                    + tex_escape(after))
    declarations = (
        r"\section*{Declarations}" + "\n"
        + r"\textbf{Funding.} " + tex_escape(data["funding"]) + r"\par" + "\n"
        + r"\textbf{Competing interests.} " + tex_escape(data["competing_interests"]) + r"\par" + "\n"
        + r"\textbf{Author contributions.} " + tex_escape(data["author_contributions"]) + r"\par" + "\n"
        + r"\textbf{Data and code availability.} " + availability + r"\par" + "\n"
        + r"\textbf{AI usage disclosure.} " + tex_escape(data["ai_usage_disclosure"]) + "\n\n"
    )
    source = replace_one(source,
                         r"\\section\*\{Declarations\}.*?(?=\\bibliographystyle\{plain\})",
                         declarations)
    return source


def render_cover(template: str, data: dict) -> str:
    author = next(item for item in data["authors"] if item["corresponding"])
    orcid_header = ("**ORCID:** https://orcid.org/" + author["orcid"] + "  "
                    if author.get("orcid") else "")
    repository_url = data.get("data_availability_url")
    repository_sentence = (
        f"The complete replication package is publicly available at {repository_url}."
        if repository_url else
        "The complete replication package is provided as supplementary material for peer review."
    )
    return template.format(author_name=author["name"],
                           affiliation=author["affiliation"], email=author["email"],
                           orcid_header=orcid_header,
                           repository_sentence=repository_sentence)


def apply(root: Path) -> dict:
    check_frozen(root)
    data = load_metadata(root)
    tex_path = root / "manuscript" / f"{NAME}.tex"
    source = tex_path.read_text(encoding="utf-8")
    updated = render_tex(source, data)
    if source != updated:
        tex_path.write_text(updated, encoding="utf-8", newline="\n")
    template = (root / "protocol/COVER_LETTER_TEMPLATE.md").read_text(encoding="utf-8")
    cover_path = root / "protocol/COVER_LETTER_DRAFT.md"
    cover = render_cover(template, data)
    if not cover_path.is_file() or cover_path.read_text(encoding="utf-8") != cover:
        cover_path.write_text(cover, encoding="utf-8", newline="\n")
    check_frozen(root)
    return {"tex_sha256": digest(tex_path), "cover_sha256": digest(cover_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-build", action="store_true", help="Only inject metadata")
    args = parser.parse_args()
    result = apply(ROOT)
    if not args.no_build:
        if ROOT != p6_flat_submission.ROOT or ROOT != p6_package_rc1.ROOT:
            raise RuntimeError("Package builders must target the same workspace")
        result["flat"] = p6_flat_submission.build()
        shutil.copy2(p6_flat_submission.STAGE / f"{NAME}.pdf",
                     ROOT / "manuscript" / f"{NAME}.pdf")
        result["replication"] = p6_package_rc1.build()
        result["pdf_sha256"] = digest(ROOT / "manuscript" / f"{NAME}.pdf")
        check_frozen(ROOT)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
