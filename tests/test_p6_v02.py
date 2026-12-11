"""Regression checks for the offline v0.2 audit, independent of model adapters."""
import json
import unittest
from pathlib import Path

from vaclab import p6_supplement

ROOT=Path(__file__).resolve().parents[1]


class P6RevisionAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonical=json.loads((ROOT/'protocol/P6_CANONICAL_METRICS.json').read_text(encoding='utf-8'))

    def test_raw_hashes_match_archived_v01(self):
        prior=json.loads((ROOT/'protocol/P6_CANONICAL_METRICS_v0.1.json').read_text(encoding='utf-8'))
        self.assertEqual(prior['raw_sha256'],self.canonical['raw_sha256'])

    def test_g3_damage_cascade_is_localized_to_completed_edits(self):
        fresh=p6_supplement.dependency(ROOT)['A1_F_Mixed']
        self.assertEqual((fresh['n'],fresh['completed_invalid'],fresh['recorded_D'],fresh['per_predicate_D']),(48,14,58,20))
        self.assertTrue(all(r['old_D']==0 for r in fresh['branches'] if not r['completed_invalid']))
        self.assertEqual(fresh,self.canonical['supplementary']['R06_dependency']['A1_F_Mixed'])

    def test_policy_plugin_identity_and_baselines(self):
        fresh=p6_supplement.rq4(ROOT)
        self.assertEqual(fresh,self.canonical['supplementary']['RQ4'])
        self.assertEqual(fresh['contrasts']['S4-minus-S3-Matched']['estimate'],0)
        self.assertLess(fresh['contrasts']['S4-minus-S1']['estimate'],0)

    def test_g2_wording_uses_variant_not_rep_id(self):
        g2=self.canonical['supplementary']['RQ2']
        self.assertEqual(g2['wording_field'],'variant')
        self.assertIn('rep_id values are 0',g2['rep_id_note'])
        self.assertGreater(g2['G2']['A1']['variant_0']['effects']['RSI_F4']['estimate'],0)
        self.assertGreater(g2['G2']['A1']['variant_1']['effects']['RSI_F4']['estimate'],0)


if __name__=='__main__':unittest.main()
