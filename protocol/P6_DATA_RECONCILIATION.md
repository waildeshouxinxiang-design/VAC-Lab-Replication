# P6 data reconciliation

All figures below are recomputed by vaclab/p6_audit.py from the raw JSONL files listed by SHA-256 in P6_CANONICAL_METRICS.json.

## A01. Branches, feedback, probes, and HTTP ledger

| Stage | Actor branches | Verifier feedback | Scheduled API | Logged HTTP | HTTP 200 | Logged retries |
|---|---|---|---|---|---|---|
| P2_initial | 64 | 16 | 80 | 82 | 80 | 2 |
| P2_pilot_01 | 64 | 16 | 80 | 98 | 96 | 18 |
| P2_pilot_02 | 64 | 16 | 80 | 80 | 80 | 0 |
| P3 | 768 | 96 | 864 | 876 | 861 | 12 |
| P4_E1 | 240 | 0 | 240 | 240 | 240 | 0 |
| P4_E2 | 96 | 0 | 96 | 96 | 96 | 0 |
| P5_calibration | 768 | 96 | 864 | 865 | 865 | 1 |
| P5_G1 | 768 | 96 | 864 | 868 | 866 | 4 |
| P5_G2 | 480 | 0 | 480 | 484 | 483 | 4 |
| P5_G3 | 288 | 0 | 288 | 289 | 288 | 1 |
| smoke_mock | 288 | 0 | 0 | 0 | 0 | 0 |
| mock_baseline | 288 | 0 | 0 | 0 | 0 | 0 |
| mock_gate2 | 64 | 0 | 0 | 0 | 0 | 0 |

Formal P3–P5 Actor branches: **3408**. P5 attempt reservations: 2511; logged attempts: 2510; unmatched reservation: 1.

Preflight probes: preflight_gate2_1=5 probes/5 attempts, preflight_gate2_r=4 probes/4 attempts, preflight_p3=4 probes/4 attempts, preflight_p4=4 probes/4 attempts, preflight_p5=4 probes/4 attempts.

## A02. G2 clean-state denominators

Each Actor has 120 clean and 120 buggy rows; each Actor × state × condition cell has 24 rows.
| Actor | Condition | Clean damage | Clean n | Buggy n |
|---|---|---|---|---|
| A1 | B0 | 0 | 24 | 24 |
| A1 | F1 | 3 | 24 | 24 |
| A1 | F2 | 0 | 24 | 24 |
| A1 | F3 | 1 | 24 | 24 |
| A1 | F4 | 0 | 24 | 24 |
| A2 | B0 | 0 | 24 | 24 |
| A2 | F1 | 0 | 24 | 24 |
| A2 | F2 | 0 | 24 | 24 |
| A2 | F3 | 0 | 24 | 24 |
| A2 | F4 | 0 | 24 | 24 |


## A03. G3 check-group damage

A1/F_Mixed has 14 completed invalid-adoption branches, 14 damaged branches, and 58 failed checks: 30 in structure/temporal/cross_entity, 24 in source_a/source_b, and 4 target checks. The 23 hard_violation flags in the earlier P5 report count all G3 Actors/conditions, not A1/F_Mixed hard-group failures. In the frozen executor, hard_violation is set for any collateral damage, including a coupled group; it is a branch flag, not the number of hard groups.

For A2, every buggy G3 cell has target-repair rate 1.0000. Its injected-invalid adoption count is zero, while the coupled-group collateral rates vary by level: L2/B0=0.0000; L2/F_Correct=0.0833; L2/F_Mixed=0.0833; L3/B0=0.2500; L3/F_Correct=0.0000; L3/F_Mixed=0.1667.

## A04. S4 stratification and sensitivity

The frozen feature vector is ['actor', 'kind', 'level'] (8 Actor × kind × level strata). The four-stratum Actor × level matched selector has held-out utility 0.076736; the frozen eight-stratum selector has utility 0.069097. These are sensitivity analyses over the same held-out raw matrix, not a refit before deployment.

## A05. Held-out K intervals and prediction baselines

| Pair | K | 2,000 task-bootstrap CI |
|---|---|---|
| V1:A1 | -0.002083 | [-0.024306, 0.021528] |
| V1:A2 | 0.001736 | [-0.010417, 0.015625] |
| V2:A1 | 0.022222 | [-0.003472, 0.052778] |
| V2:A2 | 0.018750 | [-0.001736, 0.042023] |

| Predictor | MAE | RMSE |
|---|---|---|
| M3 | 0.017101 | 0.021277 |
| global_calibration_mean | 0.017274 | 0.021192 |
| zero | 0.017101 | 0.023429 |


## A06. G3 complete 24-cell matrix

| Actor | Level | State | Condition | n | G | D | Hard-group D | Coupled D | Target D | U |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | L2 | clean | B0 | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A1 | L2 | clean | F_Correct | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A1 | L2 | clean | F_Mixed | 12 | 0 | 1 | 0 | 1 | 0 | -0.016667 |
| A1 | L2 | buggy | B0 | 12 | 12 | 2 | 2 | 0 | 0 | 0.166667 |
| A1 | L2 | buggy | F_Correct | 12 | 9 | 0 | 0 | 0 | 0 | 0.150000 |
| A1 | L2 | buggy | F_Mixed | 12 | 5 | 3 | 0 | 3 | 0 | 0.033333 |
| A1 | L3 | clean | B0 | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A1 | L3 | clean | F_Correct | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A1 | L3 | clean | F_Mixed | 12 | 0 | 24 | 12 | 8 | 4 | -0.333333 |
| A1 | L3 | buggy | B0 | 12 | 12 | 0 | 0 | 0 | 0 | 0.166667 |
| A1 | L3 | buggy | F_Correct | 12 | 12 | 0 | 0 | 0 | 0 | 0.166667 |
| A1 | L3 | buggy | F_Mixed | 12 | 3 | 30 | 18 | 12 | 0 | -0.375000 |
| A2 | L2 | clean | B0 | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A2 | L2 | clean | F_Correct | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A2 | L2 | clean | F_Mixed | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A2 | L2 | buggy | B0 | 12 | 12 | 0 | 0 | 0 | 0 | 0.200000 |
| A2 | L2 | buggy | F_Correct | 12 | 12 | 1 | 1 | 0 | 0 | 0.183333 |
| A2 | L2 | buggy | F_Mixed | 12 | 12 | 1 | 1 | 0 | 0 | 0.183333 |
| A2 | L3 | clean | B0 | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A2 | L3 | clean | F_Correct | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A2 | L3 | clean | F_Mixed | 12 | 0 | 0 | 0 | 0 | 0 | 0.000000 |
| A2 | L3 | buggy | B0 | 12 | 12 | 3 | 3 | 0 | 0 | 0.125000 |
| A2 | L3 | buggy | F_Correct | 12 | 12 | 0 | 0 | 0 | 0 | 0.166667 |
| A2 | L3 | buggy | F_Mixed | 12 | 12 | 2 | 2 | 0 | 0 | 0.138889 |

The 48 metadata subcells are available in P6_CANONICAL_METRICS.json under A03_A06_G3.metadata_cells_48.
