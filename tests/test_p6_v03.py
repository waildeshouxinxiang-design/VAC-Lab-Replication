"""Scientific integrity checks for the versioned global evaluator audit."""
from __future__ import annotations

import unittest
import json
from pathlib import Path

from vaclab.p6_figure_integrity import inspect
from vaclab.p6_numeric_integrity import inspect as inspect_numbers
from vaclab.p6_global_audit import replay, score, summarize

ROOT = Path(__file__).resolve().parents[1]


class GlobalAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.stats = replay(ROOT)
        cls.original = summarize(cls.records, "original", ROOT)
        cls.audited = summarize(cls.records, "audited", ROOT)

    def test_full_replay_and_exception_attribution(self):
        self.assertEqual(len(self.records), 3408)
        self.assertEqual(self.stats["P5_G3"]["fallback_exception_branches"], 10)
        self.assertEqual(self.stats["P5_G3"]["predicate_exception_events"], 12)
        self.assertEqual(self.stats["P5_G3"]["fallback_false_to_pass"], 38)
        self.assertEqual(self.stats["P5_G3"]["fallback_false_to_fail"], 22)
        self.assertEqual(sum(s.get("unknown_branches", 0) for s in self.stats.values()), 0)
        self.assertEqual(sum(s.get("candidate_code_unexpected_exception_branches", 0)
                             for s in self.stats.values()), 0)

    def test_unchanged_phases_and_frozen_policy(self):
        for phase in ("P3", "P4_E1", "P4_E2", "P5_calibration", "P5_G1", "P5_G2"):
            self.assertFalse(any(r["shifts"] for r in self.records if r["phase"] == phase))
        for name in ("S0", "S1", "S2", "S3", "S3-Matched", "S4"):
            self.assertEqual(self.original["policy"][name], self.audited["policy"][name])
        self.assertEqual(self.audited["policy"]["S4"]["choices"],
                         self.audited["policy"]["S3-Matched"]["choices"])

    def test_adoption_partition_and_dual_damage(self):
        self.assertEqual(self.audited["adoption"]["P4_E2"]["A1"]["mixed_partition"],
                         {"n": 16, "completed_invalid": 11,
                          "attempted_executor_rejected": 5, "no_invalid_proposal": 0})
        self.assertEqual(self.audited["adoption"]["P4_E2"]["A2"]["mixed_partition"],
                         {"n": 16, "completed_invalid": 5,
                          "attempted_executor_rejected": 0, "no_invalid_proposal": 11})
        self.assertEqual(self.original["adoption"]["P5_G3"]["A1"]["mixed"]["D_total"], 58)
        self.assertEqual(self.audited["adoption"]["P5_G3"]["A1"]["mixed"]["D_total"], 20)
        self.assertEqual(self.original["adoption"]["P5_G3"]["A1"]["mixed"]["any_collateral_damage_rate"],
                         self.audited["adoption"]["P5_G3"]["A1"]["mixed"]["any_collateral_damage_rate"])
        self.assertAlmostEqual(58/20, 2.9)
        self.assertEqual(58-20, 38)

    def test_exact_ten_fallback_cases(self):
        affected = [r for r in self.records if r["shifts"]]
        self.assertEqual([(r["row"], r["task_id"]) for r in affected],
                         [(165, "L3S03"), (166, "L3S03"),
                          (213, "L3S05"), (214, "L3S05"),
                          (237, "L3S05"), (238, "L3S05"),
                          (273, "L3S06"), (274, "L3S06"),
                          (285, "L3S06"), (286, "L3S06")])
        patterns = {165: (6, 3, {"target", "source_a", "source_b"}),
                    213: (6, 2, {"target", "source_a"}),
                    237: (5, 1, {"target", "source_a"}),
                    273: (5, 1, {"target", "source_a"})}
        for r in affected:
            representative = (165 if r["row"] in (165, 166)
                              else 213 if r["row"] in (213, 214)
                              else 237 if r["row"] in (237, 238)
                              else 273)
            old_d, new_d, failed = patterns[representative]
            self.assertEqual((r["original"]["D"], r["audited"]["D"]), (old_d, new_d))
            self.assertEqual({g for g, value in r["audited_after"].items() if not value},
                             failed)
            self.assertTrue(all(e["classification"] == "direct_invalid_dependency"
                                for e in r["exceptions"]))

    def test_p2_calibration_underestimation(self):
        delta = json.loads((ROOT/"protocol/CALIBRATION_EVALUATOR_DELTA.json").read_text(encoding="utf-8"))
        self.assertEqual(delta["s01_a1_status_injections"], 10)
        self.assertAlmostEqual(delta["cells"]["v0.2"]["B0:A1"]["normalized_net_gain"], 1/12)
        self.assertAlmostEqual(delta["cells"]["v0.2.1"]["B0:A1"]["normalized_net_gain"], -1/12)

    def test_three_valued_bounds(self):
        result = score({"target": False, "safe": True, "other": True},
                       {"target": None, "safe": None, "other": False})
        self.assertIsNone(result["U"])
        self.assertAlmostEqual(result["U_min"], -2/3)
        self.assertAlmostEqual(result["U_max"], 0)
        self.assertIsNone(result["any_damage"])

    def test_figure_integrity(self):
        self.assertEqual(inspect(ROOT/"manuscript/figures_v03")["figure_count"], 7)

    def test_manuscript_numeric_literals(self):
        result = inspect_numbers(
            ROOT/"manuscript/ACR_R2_MANUSCRIPT_v0.3.tex",
            [ROOT/"protocol/P6_CANONICAL_METRICS.json",
             ROOT/"protocol/CANONICAL_METRICS_ORIGINAL.json",
             ROOT/"protocol/CANONICAL_METRICS_AUDITED.json"])
        self.assertEqual(result["unmatched_four_decimal_literals"], 0)


if __name__ == "__main__":
    unittest.main()
