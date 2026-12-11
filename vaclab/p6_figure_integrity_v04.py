"""Data and geometry assertions for the RC1 figure set."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from .p6_figure_integrity import inspect as inspect_v03

NS = "{http://www.w3.org/2000/svg}"


def labels(path: Path) -> list[str]:
    root = ET.parse(path).getroot()
    return ["".join(element.itertext()) for element in root.iter(f"{NS}text")]


def inspect(directory: Path) -> dict:
    result = inspect_v03(directory)
    one = labels(directory/"fig1_intervention_model.svg")
    two = labels(directory/"fig2_study_design.svg")
    six = labels(directory/"fig6_policy_evaluation.svg")
    boundary = labels(directory/"fig_m3_sensitivity_boundary.svg")
    assert any("Initial task and snapshot reach Actor in both paths" in x for x in one)
    for marker in ("L3S03 clean", "row 165", "[1, 1, 1, 1, 1, 1]",
                   "[0, 0, 0, 0, 0, 0]", "[0, 0, 0, 1, 1, 1]",
                   "recorded D=6", "confirmed D=3"):
        assert any(marker in x for x in two), marker
    assert any("vertical jitter" in x and "identical" in x for x in six)
    assert "Y: Required verifier sensitivity s*" in boundary
    assert "Infeasible" in boundary and "s* >= 1" in boundary
    return result
