"""Exhaustively reconcile four-decimal manuscript result literals with metrics."""
from __future__ import annotations

import json
import re
from pathlib import Path


def numbers(obj):
    if isinstance(obj, dict):
        for value in obj.values():
            yield from numbers(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from numbers(value)
    elif isinstance(obj, (float, int)) and not isinstance(obj, bool):
        yield abs(float(obj))


def inspect(tex: Path, metrics: list[Path]):
    source = tex.read_text(encoding="utf-8")
    values = [value for path in metrics
              for value in numbers(json.loads(path.read_text(encoding="utf-8")))]
    literals = []
    for line_number, line in enumerate(source.splitlines(), 1):
        for match in re.finditer(r"(?<![0-9])[-+]?(?:0|1)\.[0-9]{4}(?![0-9])", line):
            literal = match.group()
            value = abs(float(literal))
            distance = min(abs(value-candidate) for candidate in values)
            literals.append({"line": line_number, "literal": literal, "nearest_distance": distance})
    unmatched = [item for item in literals if item["nearest_distance"] > 0.000051]
    if unmatched:
        raise AssertionError(unmatched)
    assert len(literals) >= 80, len(literals)
    for phrase in ("3,408", "36 base tasks", "72 initial snapshots",
                   "83.33", "12.50", "58 damaged groups", "20 damaged groups",
                   "11 completed it, five proposed it", "14/48"):
        assert phrase in source, phrase
    return {"four_decimal_literal_occurrences": len(literals),
            "unmatched_four_decimal_literals": 0,
            "structural_and_primary_claims": 9}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root
    print(json.dumps(inspect(
        root/"manuscript/ACR_R2_MANUSCRIPT_v0.3.tex",
        [root/"protocol/P6_CANONICAL_METRICS.json",
         root/"protocol/CANONICAL_METRICS_ORIGINAL.json",
         root/"protocol/CANONICAL_METRICS_AUDITED.json"]), sort_keys=True))
