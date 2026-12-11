"""Submission-candidate regression checks against the preserved RC1 baseline."""
from __future__ import annotations

import hashlib
import re
import tempfile
import unittest
from pathlib import Path

from vaclab.p6_submission_assets import exception_table, phase_table, taxonomy_table
from vaclab.p6_flat_submission import references
from vaclab.p6_global_audit import replay

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT/"manuscript"


class SubmissionTests(unittest.TestCase):
    def test_frozen_rc1_and_structured_abstract(self):
        frozen = {
            "ACR_R2_MANUSCRIPT_v0.4-RC1.tex":
            "cd8eb715ac752a2ff1296ce09c7aaddec5f2ce7536df46f0f69ab1d0383f678f",
            "ACR_R2_MANUSCRIPT_v0.4-RC1.pdf":
            "fc2a08c2eeb4a9ace5ba7437d4b2c57e6b622701d50efa6c98a79e3a92d1ae0c",
        }
        for name, expected in frozen.items():
            self.assertEqual(hashlib.sha256((MANUSCRIPT/name).read_bytes()).hexdigest(), expected)
        source = (MANUSCRIPT/"ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE.tex").read_text(
            encoding="utf-8")
        abstract = source.split(r"\begin{abstract}", 1)[1].split(r"\end{abstract}", 1)[0]
        for heading in ("Context", "Objective", "Method", "Results", "Conclusions"):
            self.assertIn(fr"\textbf{{{heading}:}}", abstract)
        words = len(re.sub(r"\\[A-Za-z]+", " ", abstract).split())
        self.assertGreaterEqual(words, 150)
        self.assertLessEqual(words, 250)
        self.assertIn("3,408 scheduled and recorded actor branches", source)
        self.assertIn("Our study identifies three distinct failure modes", source)
        self.assertNotIn("3,408 completed actor branches", source)

    def test_phase_summary_recomputes_from_raw_records(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)/"V10_Phases.tex"
            counts = phase_table(ROOT, output)
            self.assertEqual(sum(x["scheduled"] for x in counts.values()), 3408)
            self.assertEqual(sum(x["valid"] for x in counts.values()), 3404)
            self.assertEqual(output.read_bytes(),
                             (MANUSCRIPT/"tables_v10/V10_Phases.tex").read_bytes())

    def test_semantic_taxonomy_and_boundary_figures(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            exception_table(MANUSCRIPT/"tables_v04/V4_Exceptions.tex",
                            folder/"V4_Exceptions.tex")
            taxonomy_table(MANUSCRIPT/"tables_v02/V2T8.tex",
                           folder/"V2T8.tex")
            for name in ("V4_Exceptions.tex", "V2T8.tex"):
                self.assertEqual((folder/name).read_bytes(),
                                 (MANUSCRIPT/"tables_v10"/name).read_bytes())
        boundary = (MANUSCRIPT/"figures_v10/fig_m3_sensitivity_boundary.svg").read_text(
            encoding="utf-8")
        self.assertIn('x2="796.4" y2="175.0" stroke="#C65643"', boundary)
        self.assertIn("Infeasible", boundary)
        figure3 = (MANUSCRIPT/"figures_v10/fig3_net_utility.svg").read_text(
            encoding="utf-8")
        self.assertRegex(figure3, r'font-size="13"[^>]*>[-+0-9.]+ \[')

    def test_source_dependencies_and_bibliography(self):
        source = (MANUSCRIPT/"ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE.tex").read_text(
            encoding="utf-8")
        tables, figures = references(source)
        self.assertEqual((len(tables), len(figures)), (17, 7))
        self.assertTrue(all((MANUSCRIPT/path).is_file() for path in tables+figures))
        bib = (MANUSCRIPT/"references.bib").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"(?m)^@\w+\{", bib)), 32)
        self.assertNotIn("and others", bib)
        self.assertIn("10.1109/TSE.2014.2372785", bib)
        self.assertIn("Published online 3 November 2026", bib)
        self.assertIn("direct source violation (1->0)",
                      (MANUSCRIPT/"tables_v10/V4_Exceptions.tex").read_text(encoding="utf-8"))

    def test_taxonomy_invariance_after_predicate_correction(self):
        records, _ = replay(ROOT)
        changed = [r for r in records
                   if r["original_after"] != r["audited_after"]]
        self.assertEqual(len(changed), 10)
        self.assertTrue(all(r["original"]["D"] >= 1 and r["audited"]["D"] >= 1
                            for r in changed))


if __name__ == "__main__":
    unittest.main()
