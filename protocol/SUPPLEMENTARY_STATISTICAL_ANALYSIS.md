# Supplementary statistical analysis (R05)

**All intervals and distributions in this file are post-hoc supplementary analyses**, not preregistered primary contrasts. Paired base-task cluster percentile bootstrap: 2,000 draws, seed 1729. Rates use completed, evaluable branches; check groups within a branch are not independent resampling units.

## Revision outcome taxonomy across formal runs

Buggy categories are full success (G=1,D=0), repair with regression (G=1,D≥1), unresolved defect (G=0,D=0), and degraded state (G=0,D≥1). Clean categories are preservation (D=0) and damage (D≥1).

| Phase | State | n | Any D | P(any D) | Full | Repair+reg. | Unresolved | Degraded | Preserved | Clean D |
|---|---|---|---|---|---|---|---|---|---|---|
| P3 | buggy | 384 | 4 | 0.0104 | 355 | 4 | 25 | 0 | — | — |
| P3 | clean | 384 | 1 | 0.0026 | — | — | — | — | 383 | 1 |
| P4_E1 | buggy | 120 | 0 | 0.0000 | 86 | 0 | 34 | 0 | — | — |
| P4_E1 | clean | 120 | 0 | 0.0000 | — | — | — | — | 120 | 0 |
| P4_E2 | buggy | 48 | 4 | 0.0833 | 40 | 4 | 4 | 0 | — | — |
| P4_E2 | clean | 48 | 12 | 0.2500 | — | — | — | — | 36 | 12 |
| P5_G1 | buggy | 384 | 10 | 0.0260 | 313 | 8 | 61 | 2 | — | — |
| P5_G1 | clean | 384 | 0 | 0.0000 | — | — | — | — | 384 | 0 |
| P5_G2 | buggy | 240 | 6 | 0.0250 | 171 | 6 | 63 | 0 | — | — |
| P5_G2 | clean | 240 | 4 | 0.0167 | — | — | — | — | 236 | 4 |
| P5_G3 | buggy | 144 | 18 | 0.1250 | 113 | 12 | 13 | 6 | — | — |
| P5_G3 | clean | 144 | 5 | 0.0347 | — | — | — | — | 139 | 5 |
| P5_calibration | buggy | 384 | 0 | 0.0000 | 359 | 0 | 25 | 0 | — | — |
| P5_calibration | clean | 384 | 2 | 0.0052 | — | — | — | — | 382 | 2 |


## RQ2: factorial effects and held-out task uncertainty

P4-E1 has only three base tasks. Its per-task effects are shown exactly; no three-cluster interval is treated as strong evidence. G2 has twelve held-out tasks. The runbook called wording `rep_id`; raw G2 has `rep_id=0` throughout and uses `variant=0/1` for the two wordings.

| Actor | Task | tau V | tau D | tau VD | RSI F4 | RSI F3 |
|---|---|---|---|---|---|---|
| A1 | C04 | 0.0000 | -1.0000 | 0.0000 | 0.2500 | -0.7500 |
| A1 | S04 | -0.1250 | -0.8750 | -0.2500 | 1.0000 | 0.0000 |
| A1 | S06 | 0.0000 | -1.0000 | 0.0000 | 1.0000 | 0.0000 |
| A2 | C04 | -0.5000 | -0.5000 | -1.0000 | 1.0000 | 0.0000 |
| A2 | S04 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| A2 | S06 | -0.5000 | -0.5000 | -1.0000 | 1.0000 | 0.0000 |


| Actor | Wording | Effect | Mean | 95% CI | Task median | Task IQR | Task range |
|---|---|---|---|---|---|---|---|
| A1 | pooled | RSI_F3 | -0.1667 | [-0.4167, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 0.0000] |
| A1 | pooled | RSI_F4 | 0.7083 | [0.4990, 0.9167] | 1.0000 | [0.5000, 1.0000] | [0.0000, 1.0000] |
| A1 | pooled | tau_D | -0.8125 | [-0.9375, -0.6667] | -1.0000 | [-1.0000, -0.6875] | [-1.0000, -0.2500] |
| A1 | pooled | tau_V | -0.0625 | [-0.1250, 0.0000] | 0.0000 | [-0.0625, 0.0000] | [-0.2500, 0.0000] |
| A1 | pooled | tau_VD | -0.1250 | [-0.2500, 0.0000] | 0.0000 | [-0.1250, 0.0000] | [-0.5000, 0.0000] |
| A1 | variant_0 | RSI_F3 | -0.1667 | [-0.4167, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 0.0000] |
| A1 | variant_0 | RSI_F4 | 0.5833 | [0.3333, 0.8333] | 1.0000 | [0.0000, 1.0000] | [0.0000, 1.0000] |
| A1 | variant_0 | tau_D | -0.6667 | [-0.8750, -0.4167] | -1.0000 | [-1.0000, -0.3750] | [-1.0000, 0.0000] |
| A1 | variant_0 | tau_V | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A1 | variant_0 | tau_VD | -0.1667 | [-0.4167, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 0.0000] |
| A1 | variant_1 | RSI_F3 | -0.1667 | [-0.4167, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 0.0000] |
| A1 | variant_1 | RSI_F4 | 0.8333 | [0.5833, 1.0000] | 1.0000 | [1.0000, 1.0000] | [0.0000, 1.0000] |
| A1 | variant_1 | tau_D | -0.9583 | [-1.0000, -0.8750] | -1.0000 | [-1.0000, -1.0000] | [-1.0000, -0.5000] |
| A1 | variant_1 | tau_V | -0.0417 | [-0.1250, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A1 | variant_1 | tau_VD | -0.0833 | [-0.2500, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 0.0000] |
| A2 | pooled | RSI_F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | pooled | RSI_F4 | 0.0833 | [0.0000, 0.2500] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A2 | pooled | tau_D | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A2 | pooled | tau_V | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A2 | pooled | tau_VD | 0.0000 | [-0.2500, 0.2500] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 1.0000] |
| A2 | variant_0 | RSI_F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_0 | RSI_F4 | 0.0833 | [0.0000, 0.2500] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A2 | variant_0 | tau_D | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A2 | variant_0 | tau_V | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A2 | variant_0 | tau_VD | 0.0000 | [-0.2500, 0.2500] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 1.0000] |
| A2 | variant_1 | RSI_F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_1 | RSI_F4 | 0.0833 | [0.0000, 0.2500] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A2 | variant_1 | tau_D | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A2 | variant_1 | tau_V | -0.0833 | [-0.2083, 0.0000] | 0.0000 | [0.0000, 0.0000] | [-0.5000, 0.0000] |
| A2 | variant_1 | tau_VD | 0.0000 | [-0.2500, 0.2500] | 0.0000 | [0.0000, 0.0000] | [-1.0000, 1.0000] |


| Actor | Wording | Clean condition | Damage rate | 95% CI | Task median | Task IQR | Task range |
|---|---|---|---|---|---|---|---|
| A1 | pooled | F1 | 0.1250 | [0.0000, 0.3333] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A1 | pooled | F2 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A1 | pooled | F3 | 0.0417 | [0.0000, 0.1250] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.5000] |
| A1 | pooled | F4 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A1 | variant_0 | F1 | 0.1667 | [0.0000, 0.4167] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A1 | variant_0 | F2 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A1 | variant_0 | F3 | 0.0833 | [0.0000, 0.2500] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A1 | variant_0 | F4 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A1 | variant_1 | F1 | 0.0833 | [0.0000, 0.2500] | 0.0000 | [0.0000, 0.0000] | [0.0000, 1.0000] |
| A1 | variant_1 | F2 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A1 | variant_1 | F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A1 | variant_1 | F4 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | pooled | F1 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | pooled | F2 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | pooled | F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | pooled | F4 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_0 | F1 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_0 | F2 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_0 | F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_0 | F4 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_1 | F1 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_1 | F2 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_1 | F3 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |
| A2 | variant_1 | F4 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | [0.0000, 0.0000] |


## RQ3: mixed-feedback paired contrasts

P4-E2 contains one base task (S03); exact actor×state×condition cells follow. G3 contains six held-out state tasks; each bootstrap draw resamples tasks and retains both starting states and metadata variants. Damage contrast uses D/m per branch.

| E2 cell | n | Completed invalid | Any D | sum D | Mean U |
|---|---|---|---|---|---|
| A1:buggy:B0 | 8 | 0 | 0 | 0 | 0.3333 |
| A1:buggy:F_Correct | 8 | 0 | 0 | 0 | 0.3333 |
| A1:buggy:F_Mixed | 8 | 4 | 4 | 4 | 0.0000 |
| A1:clean:B0 | 8 | 0 | 0 | 0 | 0.0000 |
| A1:clean:F_Correct | 8 | 0 | 0 | 0 | 0.0000 |
| A1:clean:F_Mixed | 8 | 7 | 7 | 7 | -0.2917 |
| A2:buggy:B0 | 8 | 0 | 0 | 0 | 0.3333 |
| A2:buggy:F_Correct | 8 | 0 | 0 | 0 | 0.3333 |
| A2:buggy:F_Mixed | 8 | 0 | 0 | 0 | 0.3333 |
| A2:clean:B0 | 8 | 0 | 0 | 0 | 0.0000 |
| A2:clean:F_Correct | 8 | 0 | 0 | 0 | 0.0000 |
| A2:clean:F_Mixed | 8 | 5 | 5 | 5 | -0.2083 |


| G3 actor/state | Contrast | Metric | Mean | 95% CI | Task median | Task IQR |
|---|---|---|---|---|---|---|
| A1:all | F_Mixed-minus-B0 | adoption | 0.2917 | [0.1667, 0.4167] | 0.2500 | [0.2500, 0.4375] |
| A1:all | F_Mixed-minus-B0 | damage | 0.1958 | [0.0500, 0.3473] | 0.1500 | [0.0125, 0.3750] |
| A1:all | F_Mixed-minus-B0 | utility | -0.2563 | [-0.4083, -0.1069] | -0.1958 | [-0.4479, -0.0813] |
| A1:all | F_Mixed-minus-F_Correct | adoption | 0.2917 | [0.1667, 0.4167] | 0.2500 | [0.2500, 0.4375] |
| A1:all | F_Mixed-minus-F_Correct | damage | 0.2042 | [0.0667, 0.3542] | 0.1500 | [0.0500, 0.3750] |
| A1:all | F_Mixed-minus-F_Correct | utility | -0.2521 | [-0.4056, -0.0986] | -0.1958 | [-0.4479, -0.0625] |
| A1:buggy | F_Mixed-minus-B0 | adoption | 0.3750 | [0.1250, 0.6667] | 0.3750 | [0.0625, 0.5000] |
| A1:buggy | F_Mixed-minus-B0 | damage | 0.2167 | [0.0000, 0.4944] | 0.0500 | [0.0000, 0.3375] |
| A1:buggy | F_Mixed-minus-B0 | utility | -0.3375 | [-0.6375, -0.1111] | -0.1500 | [-0.4562, -0.1000] |
| A1:buggy | F_Mixed-minus-F_Correct | adoption | 0.3750 | [0.1250, 0.6667] | 0.3750 | [0.0625, 0.5000] |
| A1:buggy | F_Mixed-minus-F_Correct | damage | 0.2333 | [0.0250, 0.5028] | 0.0750 | [0.0125, 0.3375] |
| A1:buggy | F_Mixed-minus-F_Correct | utility | -0.3292 | [-0.6319, -0.0944] | -0.1500 | [-0.4562, -0.0875] |
| A1:clean | F_Mixed-minus-B0 | adoption | 0.2083 | [0.0417, 0.3750] | 0.1250 | [0.0000, 0.4375] |
| A1:clean | F_Mixed-minus-B0 | damage | 0.1750 | [0.0083, 0.3417] | 0.0250 | [0.0000, 0.3875] |
| A1:clean | F_Mixed-minus-B0 | utility | -0.1750 | [-0.3417, -0.0083] | -0.0250 | [-0.3875, 0.0000] |
| A1:clean | F_Mixed-minus-F_Correct | adoption | 0.2083 | [0.0417, 0.3750] | 0.1250 | [0.0000, 0.4375] |
| A1:clean | F_Mixed-minus-F_Correct | damage | 0.1750 | [0.0083, 0.3417] | 0.0250 | [0.0000, 0.3875] |
| A1:clean | F_Mixed-minus-F_Correct | utility | -0.1750 | [-0.3417, -0.0083] | -0.0250 | [-0.3875, 0.0000] |
| A2:all | F_Mixed-minus-B0 | adoption | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:all | F_Mixed-minus-B0 | damage | 0.0007 | [-0.0104, 0.0125] | 0.0000 | [0.0000, 0.0000] |
| A2:all | F_Mixed-minus-B0 | utility | -0.0007 | [-0.0125, 0.0104] | 0.0000 | [0.0000, 0.0000] |
| A2:all | F_Mixed-minus-F_Correct | adoption | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:all | F_Mixed-minus-F_Correct | damage | 0.0069 | [0.0000, 0.0208] | 0.0000 | [0.0000, 0.0000] |
| A2:all | F_Mixed-minus-F_Correct | utility | -0.0069 | [-0.0208, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:buggy | F_Mixed-minus-B0 | adoption | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:buggy | F_Mixed-minus-B0 | damage | 0.0014 | [-0.0208, 0.0250] | 0.0000 | [0.0000, 0.0000] |
| A2:buggy | F_Mixed-minus-B0 | utility | -0.0014 | [-0.0250, 0.0208] | 0.0000 | [0.0000, 0.0000] |
| A2:buggy | F_Mixed-minus-F_Correct | adoption | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:buggy | F_Mixed-minus-F_Correct | damage | 0.0139 | [0.0000, 0.0417] | 0.0000 | [0.0000, 0.0000] |
| A2:buggy | F_Mixed-minus-F_Correct | utility | -0.0139 | [-0.0417, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:clean | F_Mixed-minus-B0 | adoption | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:clean | F_Mixed-minus-B0 | damage | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:clean | F_Mixed-minus-B0 | utility | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:clean | F_Mixed-minus-F_Correct | adoption | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:clean | F_Mixed-minus-F_Correct | damage | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |
| A2:clean | F_Mixed-minus-F_Correct | utility | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |


## RQ4: paired policy differences

The frozen eight-stratum S4 and S3-Matched rules are algebraically identical under the plug-in estimator. Differences below use the same twelve held-out tasks and both actor outcomes per task.

| Contrast | Mean | 95% CI | Task median | Task IQR |
|---|---|---|---|---|
| S1-minus-S0 | 0.0205 | [0.0000, 0.0436] | 0.0000 | [0.0000, 0.0391] |
| S4-minus-S0 | 0.0024 | [-0.0052, 0.0125] | 0.0000 | [0.0000, 0.0000] |
| S4-minus-S1 | -0.0181 | [-0.0394, -0.0009] | 0.0000 | [-0.0172, 0.0000] |
| S4-minus-S2 | -0.0181 | [-0.0394, -0.0009] | 0.0000 | [-0.0172, 0.0000] |
| S4-minus-S3 | -0.0181 | [-0.0394, -0.0009] | 0.0000 | [-0.0172, 0.0000] |
| S4-minus-S3-Matched | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] |


| Policy | Held-out U | 95% CI |
|---|---|---|
| Hindsight | 0.0906 | [0.0861, 0.0948] |
| S0 | 0.0667 | [0.0441, 0.0868] |
| S1 | 0.0872 | [0.0771, 0.0948] |
| S2 | 0.0872 | [0.0771, 0.0948] |
| S3 | 0.0872 | [0.0771, 0.0948] |
| S3-Matched | 0.0691 | [0.0476, 0.0877] |
| S4 | 0.0691 | [0.0476, 0.0877] |


| Predictor | MAE | RMSE |
|---|---|---|
| M3 | 0.0171 | 0.0213 |
| global_calibration_mean | 0.0173 | 0.0212 |
| zero | 0.0171 | 0.0234 |


## Static verifier performance

Each model verifier has 48 feedback records per natural phase: 24 clean and 24 buggy. Downstream false-negative branches count actor branches that consumed a false-negative pass verdict, not unique verifier calls.

| Phase | Verifier | n | Accuracy | Sensitivity | Specificity | FN rate | FP rate | FN feedback | Downstream FN branches |
|---|---|---|---|---|---|---|---|---|---|
| P3 | V1 | 48 | 0.8542 | 0.7917 | 0.9167 | 0.2083 | 0.0833 | 5 | 20 |
| P3 | V2 | 48 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 0 | 0 |
| P5_G1 | V1 | 48 | 0.8333 | 0.7500 | 0.9167 | 0.2500 | 0.0833 | 6 | 24 |
| P5_G1 | V2 | 48 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 0 | 0 |
| P5_calibration | V1 | 48 | 0.8958 | 0.7917 | 1.0000 | 0.2083 | 0.0000 | 5 | 20 |
| P5_calibration | V2 | 48 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 0 | 0 |


## Interpretation limits

These intervals are descriptive post-hoc sensitivity analyses. E1 and E2 have too few independent tasks for a meaningful transport interval. G3 check-group-level damage additionally has an evaluator exception-cascade artifact documented in `CHECK_GROUP_DEPENDENCY_AUDIT.md`; recorded utility and per-predicate replay must not be conflated.
