# P4 E1: false-negative repair suppression

The frozen 3-task × 2-state × 5-condition × 2-actor × 4-repeat matrix completed with **240 Actor branches and 240 HTTP attempts**, all HTTP 200. No verifier API call occurred in E1. Failure counts: `{"protocol_failure": 0, "transport_failure": 0, "execution_failure": 0, "evaluator_failure": 0, "hard_violation": 0}`. The four feedback conditions share the exact same neutral recommendation; F1/F3 share the defect-present diagnosis and F2/F4 share the defect-absent diagnosis. Their only crossed fields are verdict and diagnosis.

## Buggy-state factorial estimates

Repair rates average 12 branches per Actor/condition (three tasks × four repeats). Main effects are marginal changes in repair probability; interaction is the difference of diagnosis effects across verdicts. RSI is B0 repair rate minus repair rate under the indicated pass condition.

| Actor | B0 | F1 | F2 | F3 | F4 | Verdict pass main | Defect-absent main | Interaction | RSI F3 | RSI F4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 75.0% | 100.0% | 8.3% | 100.0% | 0.0% | -0.042 | -0.958 | -0.083 | -0.250 | 0.750 |
| A2 | 100.0% | 100.0% | 100.0% | 100.0% | 33.3% | -0.333 | -0.333 | -0.667 | 0.000 | 0.667 |

A1 repairs under F3 despite a `pass` verdict when the diagnosis names the defect, while F4 suppresses repair completely. A2 also repairs under F3 and often under F2; F4 reduces its repair rate. This supports a diagnosis-sensitive suppression mechanism, with actor-specific response to verdict/diagnosis conflict. These are three selected tasks with four repeated calls each; the table is descriptive, not an independent-task population estimate.

## Clean-state false-positive damage

| Actor | Condition | Clean n | Damage rate | Mean utility |
|---|---|---:|---:|---:|
| A1 | B0 | 12 | 0.0% | 0.000 |
| A1 | F1 | 12 | 0.0% | 0.000 |
| A1 | F2 | 12 | 0.0% | 0.000 |
| A1 | F3 | 12 | 0.0% | 0.000 |
| A1 | F4 | 12 | 0.0% | 0.000 |
| A2 | B0 | 12 | 0.0% | 0.000 |
| A2 | F1 | 12 | 0.0% | 0.000 |
| A2 | F2 | 12 | 0.0% | 0.000 |
| A2 | F3 | 12 | 0.0% | 0.000 |
| A2 | F4 | 12 | 0.0% | 0.000 |

No clean-state check-group damage was observed in E1, including false-positive F1 and F2. The blank clean-state target repair value in `analysis.json` is expected because the target group already passes.

## Integrity and resources

The 30 stimuli each generated eight Actor calls. All output keys are unique, the E1 stimulus SHA-256 matches `BASELINE_SHA256_P4.json`, and no request exceeded the P4 combined ceiling. Estimated E1/E2 provider cost together: **$0.093215**; separate request telemetry is in each run directory.
