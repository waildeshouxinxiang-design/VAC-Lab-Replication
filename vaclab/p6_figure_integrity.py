"""Check data-to-axis mapping and text bounds in versioned v0.3 SVG figures."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

NAMESPACE = "{http://www.w3.org/2000/svg}"


def _text(root):
    return [(element, "".join(element.itertext()))
            for element in root.iter(f"{NAMESPACE}text")]


def inspect(directory: Path):
    files = sorted(directory.glob("*.svg"))
    assert len(files) == 7, len(files)
    bounds = {}
    for path in files:
        root = ET.parse(path).getroot()
        _, _, width, height = map(float, root.attrib["viewBox"].split())
        elements = _text(root)
        violations = []
        for element, content in elements:
            x, y = float(element.attrib["x"]), float(element.attrib["y"])
            size = float(element.attrib["font-size"])
            anchor = element.attrib.get("text-anchor", "start")
            # Conservative Arial/Helvetica width bound for the actual SVG text.
            extent = len(content) * size * .60
            left = x if anchor == "start" else x-extent if anchor == "end" else x-extent/2
            right = x+extent if anchor == "start" else x if anchor == "end" else x+extent/2
            if left < -1 or right > width+1 or y-size < -1 or y > height+1:
                violations.append({"text": content, "x": x, "y": y,
                                   "estimated_left": left, "estimated_right": right})
        bounds[path.name] = {"viewBox": [width, height], "text_elements": len(elements),
                             "estimated_out_of_bounds": violations}
    fig4 = ET.parse(directory/"fig4_repair_suppression.svg").getroot()
    labels = _text(fig4)
    expected = {"F1 1.000": 756, "F2 0.250": 756, "F3 1.000": 966, "F4 0.125": 966}
    for label, x in expected.items():
        assert any(content == label and abs(float(element.attrib["x"])-x) < 1e-8
                   for element, content in labels), (label, x)
    assert any(content == "Fail verdict" and float(element.attrib["x"]) == 745
               for element, content in labels)
    assert any(content == "Pass verdict" and float(element.attrib["x"]) == 955
               for element, content in labels)
    fig5 = ET.parse(directory/"fig5_error_adoption.svg").getroot()
    five = _text(fig5)
    assert any(content == "P4-E2 A1" for _, content in five)
    assert any(content.startswith("11 / 5 / 0") for _, content in five)
    fig1 = ET.parse(directory/"fig1_intervention_model.svg").getroot()
    one = [content for _, content in _text(fig1)]
    for required in ("Initial X0", "Final X1", "Ideal task vector",
                     "Hidden evaluator M", "Measurement validity"):
        assert required in one, required
    assert any("B0 autonomous bypass" in content for content in one)
    fig6 = ET.parse(directory/"fig6_policy_evaluation.svg").getroot()
    six = [content for _, content in _text(fig6)]
    assert "S4 - S1" in six
    assert any("-0.0181/-0.0181" in content and "[-0.0394,-0.0009]" in content
               for content in six), "S4-S1 paired estimate/interval"
    assert not any(entry["estimated_out_of_bounds"] for entry in bounds.values()), bounds
    return {"figure_count": len(files), "figure4_g2_a1": expected,
            "figure5_p4_e2_a1": {"completed": 11, "executor_rejected": 5,
                                 "no_invalid_proposal": 0},
            "bounds": bounds}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--figures", type=Path, default=Path("manuscript/figures_v03"))
    arguments = parser.parse_args()
    print(json.dumps(inspect(arguments.figures), sort_keys=True))
