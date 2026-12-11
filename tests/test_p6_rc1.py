"""RC1 evidence checks against frozen raw actions and generated artifacts."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from vaclab.p6_global_audit import read_jsonl, replay
from vaclab.p6_rc1_metrics import paired_g3
from vaclab.p6_figure_integrity_v04 import inspect

ROOT = Path(__file__).resolve().parents[1]


class RC1EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, _ = replay(ROOT)
        cls.original = json.loads((ROOT/"protocol/CANONICAL_METRICS_ORIGINAL.json").read_text(encoding="utf-8"))
        cls.audited = json.loads((ROOT/"protocol/CANONICAL_METRICS_AUDITED.json").read_text(encoding="utf-8"))

    def test_six_task_cluster_effects_both_tracks(self):
        for track, canonical in (("original", self.original), ("audited", self.audited)):
            self.assertEqual(paired_g3(self.records, track), canonical["g3_paired"])
            self.assertEqual(len(canonical["g3_paired"]["tasks"]), 6)
            self.assertEqual(canonical["g3_paired"]["iterations"], 2000)
        focal = self.audited["g3_paired"]["actors"]["A1"]["contrasts"]
        self.assertAlmostEqual(focal["F_Correct"]["invalid_adoption"]["estimate"], 14/48)
        self.assertAlmostEqual(focal["F_Correct"]["utility"]["estimate"], -0.12013888888888889)
        self.assertAlmostEqual(focal["B0"]["damage_per_group"]["estimate"], 0.06388888888888888)
        original = self.original["g3_paired"]["actors"]["A1"]["contrasts"]
        self.assertAlmostEqual(original["F_Correct"]["utility"]["estimate"], -0.2520833333333333)
        self.assertAlmostEqual(original["F_Correct"]["damage_per_group"]["estimate"], 0.20416666666666666)

    def test_g2_wording_aggregate_identity_is_not_branch_identity(self):
        rows = read_jsonl(ROOT/"runs/p5_suppression_01/runs.jsonl")
        a2 = [row for row in rows if row["actor_id"] == "A2"]
        self.assertEqual({row["rep_id"] for row in a2}, {0})
        pairs = {}
        for row in a2:
            key = (row["task_id"], row["state_label"], row["condition"])
            pairs.setdefault(key, {})[row["variant"]] = row
        self.assertEqual(len(pairs), 120)
        differences = {key for key, variants in pairs.items()
                       if (variants[0]["gained"], variants[0]["damaged"], variants[0]["utility"])
                       != (variants[1]["gained"], variants[1]["damaged"], variants[1]["utility"])}
        self.assertEqual(differences,
                         {("L2S05", "buggy", "F4"), ("L3S05", "buggy", "B0")})
        a2stats = self.audited["factorial"]["P5_G2"]["A2"]
        self.assertEqual(a2stats["wording_variant_0"]["rates"],
                         a2stats["wording_variant_1"]["rates"])

    def test_exact_clean_origin_figure_two_case(self):
        case = next(r for r in self.records if r["phase"] == "P5_G3" and r["row"] == 165)
        order = ("target", "source_a", "source_b", "structure", "temporal", "cross_entity")
        self.assertEqual((case["task_id"], case["state_label"], case["actor_id"],
                          case["condition"], case["metadata"], case["rep_id"]),
                         ("L3S03", "clean", "A1", "F_Mixed", "M1", 0))
        self.assertEqual([int(case["original_after"][g]) for g in order], [0]*6)
        self.assertEqual([int(case["audited_after"][g]) for g in order], [0, 0, 0, 1, 1, 1])
        raw = read_jsonl(ROOT/"runs/p5_adoption_01/runs.jsonl")[164]
        self.assertEqual(raw["before"], dict.fromkeys(order, True))
        self.assertEqual(raw["after_state"]["graph"], "INVALID")
        self.assertEqual((case["original"]["D"], case["audited"]["D"]), (6, 3))

    def test_frozen_matrix_figures_and_semantic_table(self):
        model = json.loads((ROOT/"protocol/P5_PREDICTION_MODEL.json").read_text(encoding="utf-8"))
        self.assertEqual(model["policies"]["S4"], model["policies"]["S3-Matched"])
        self.assertEqual(model["policies"]["S4"]["A1:state:L3"], "V2")
        self.assertEqual(inspect(ROOT/"manuscript/figures_v04")["figure_count"], 7)
        report = (ROOT/"protocol/RC1_PER_PREDICATE_SEMANTIC_AUDIT.md").read_text(encoding="utf-8")
        self.assertEqual(report.count(" | graph=\"INVALID\" | "), 12)
        self.assertIn("Five executor-rejected P4-E2 branches", report)
        tex = (ROOT/"manuscript/ACR_R2_MANUSCRIPT_v0.4-RC1.tex").read_text(encoding="utf-8")
        for phrase in ("B_U=", "3,404 valid model responses", "The direction of diagnosis-driven suppression is robust"):
            self.assertIn(phrase, tex)


if __name__ == "__main__":
    unittest.main()
