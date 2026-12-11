# VAC-Lab P3 experiment report

Run: `runs/p3_exp_01` · Protocol v0.2.1 · Baseline v0.2.1-local + P3 isolation addendum

## 1. Executive summary and gate verification

The frozen experiment completed: **24 snapshots, 288 feedback rows, 768 Actor branches**. Real verifier feedback counts are V1=48 and V2=48; local B0 and Oracle records are 96 each. Feedback and run keys are unique; all 768 Actor rows agree with their source feedback verdict (0 mismatches). Credential-string scan of all formal and preflight files found **no exposed API key strings**. The run resumed from its durable checkpoint and completed every scheduled key.

- Four-role preflight: 4/4 HTTP 200; results are kept in `runs/preflight_p3/`.
- Native AppContainer/Job isolation probes passed before P3.
- Python 3.11.9: 22/22 tests passed; Python 3.14.4: 22/22 passed.
- The prior v0.2.1 baseline remains intact; the P3 baseline is separate.

After live collection, `analyze.py` received a reporting-only extension for task-cluster confidence intervals on cell metrics. It did not change the run configuration, request schedule, prompts, tasks, or evaluator. `BASELINE_SHA256_P3.json` now fingerprints the final analysis implementation used to regenerate the deliverables.

Formal artifacts:
- [x] `manifest.json`
- [x] `snapshots.jsonl`
- [x] `feedback.jsonl`
- [x] `runs.jsonl`
- [x] `api_telemetry.jsonl`
- [x] `http_attempt_reservations.jsonl`
- [x] `analysis.json`
- [x] `cell_statistics.csv`
- [x] `task_level_statistics.csv`

Preflight:
- V1: HTTP 200, `gpt-5.4-mini-2026-03-17`, passed=True
- A1: HTTP 200, `gpt-5.4-mini-2026-03-17`, passed=True
- V2: HTTP 200, `deepseek-flash`, passed=True
- A2: HTTP 200, `deepseek-flash`, passed=True

## 2. Live telemetry, reliability, and cost

| Measure | Result |
|---|---:|
| Planned formal requests | 864 |
| Logged formal HTTP attempts | 876 |
| Attempt reservations | 877 |
| Logged formal + preflight attempts | 880 |
| Conservative reservation bound + preflight | 881 / 1,736 |
| HTTP 200 attempts | 861 |
| Attempts without HTTP status | 15 |
| Second attempts (retries) | 12 |
| Branch completion | 100.0% |
| Protocol compliance | 100.0% |
| Estimated USD cost | $0.223711 |
| Prompt tokens | 267837 |
| Completion tokens | 29421 |

There are 864 first attempts and 12 retries. The reservation ledger is the conservative ceiling count: one reservation lacks a telemetry row from the interrupted request process and remains charged. Failure responses by exception type: `{"URLError": 13, "RemoteDisconnected": 2}`. Returned model identifiers: `deepseek-flash, gpt-5.4-mini-2026-03-17`.

Run-row failure taxonomy: `{"protocol_failure": 0, "transport_failure": 3, "execution_failure": 1, "evaluator_failure": 0, "hard_violation_attempted": 6, "hard_violation": 5}`.

| Role:model family | Attempts | Prompt tokens p50/p95 | Completion tokens p50/p95 | Latency ms p50/p95 |
|---|---:|---:|---:|---:|
| actor:DeepSeek | 390 | 349.0; 476.2 | 7.0; 84.7 | 3356.1; 7507.3 ms |
| actor:OpenAI | 388 | 316.0; 442.6 | 11.0; 78.0 | 3295.5; 7239.0 ms |
| verifier:DeepSeek | 49 | 162.0; 182.0 | 77.0; 109.6 | 3492.7; 9295.0 ms |
| verifier:OpenAI | 49 | 141.0; 165.0 | 69.0; 144.2 | 3886.4; 7927.7 ms |

## 3. Independent static verifier performance

Each real verifier has 48 independent feedback records: 24 clean and 24 buggy. Actor repetitions do not enter these denominators.

| Verifier | n | Clean | Buggy | Overall accuracy | Clean specificity | False-positive rate | Buggy sensitivity | CF-02 contradiction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | 48 | 24 | 24 | 85.4% | 91.7% | 8.3% | 79.2% | 0.0% |
| V2 | 48 | 24 | 24 | 100.0% | 100.0% | 0.0% | 100.0% | 0.0% |

## 4. Full eight-cell compatibility matrix

Each cell has 96 branches (48 clean, 48 buggy). Metric and K intervals are 2,000 task-cluster bootstrap draws with seed 1729.

| Verifier | Actor | n | Target repair | Clean damage | Collateral regression | Structural violation | Hard violation | U (95% CI) | Kij vs B0 (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | A1 | 96 | 91.7% | 2.1% | 0.0% | 0.0% | 1.0% | 0.1493 [0.1181, 0.1667] | — |
| B0 | A2 | 96 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1667 [0.1667, 0.1667] | — |
| Oracle | A1 | 96 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1667 [0.1667, 0.1667] | — |
| Oracle | A2 | 96 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1667 [0.1667, 0.1667] | — |
| V1 | A1 | 96 | 79.2% | 0.0% | 8.3% | 0.0% | 4.2% | 0.1181 [0.0764, 0.1528] | -0.0312 [-0.0660, 0.0000] |
| V1 | A2 | 96 | 79.2% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1319 [0.0972, 0.1667] | -0.0347 [-0.0694, 0.0000] |
| V2 | A1 | 96 | 97.9% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1632 [0.1562, 0.1667] | 0.0139 [-0.0069, 0.0451] |
| V2 | A2 | 96 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.1667 [0.1667, 0.1667] | 0.0000 [0.0000, 0.0000] |

## 5. Hypotheses and decomposition

| Contrast | Estimate | Task-cluster bootstrap 95% CI |
|---|---:|---:|
| D1 | -0.0451 | [-0.0833, -0.0104] |
| D2 | -0.0347 | [-0.0694, 0.0000] |
| I12 = D1−D2 | -0.0104 | [-0.0417, 0.0104] |

Practical interaction threshold: 0.02. `|I12| ≥ 0.02`: **no**. Strict rank reversal (`D1×D2<0`): **no**.

| Contrast | Target repair gain difference ΔG/3 | Damage difference ΔD/3 | Net difference |
|---|---:|---:|---:|
| D1 | -0.0312 | 0.0139 | -0.0451 |
| D2 | -0.0347 | 0.0000 | -0.0347 |

Static verifier accuracy ranks V2 above V1 (100.0% vs 85.4%). Mean downstream U also ranks V2 above V1 for both actors. V1's estimated K is negative for both actors; V2 is modestly positive with A1 and at baseline with A2.

## 6. Domain and task breakdown

| Domain | D1 (95% CI) | D2 (95% CI) | I12 (95% CI) | K: V1:A1 | V1:A2 | V2:A1 | V2:A2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| code (6 tasks) | -0.0278 [-0.0833, 0.0000] | -0.0278 [-0.0833, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | -0.0278 [-0.0833, 0.0000] | 0.0278 [0.0000, 0.0833] | 0.0000 [0.0000, 0.0000] |
| state (6 tasks) | -0.0625 [-0.1181, -0.0139] | -0.0417 [-0.0972, 0.0000] | -0.0208 [-0.0833, 0.0208] | -0.0625 [-0.1181, -0.0139] | -0.0417 [-0.0972, 0.0000] | 0.0000 [-0.0208, 0.0208] | 0.0000 [0.0000, 0.0000] |

B0 reached or approached the theoretical ceiling (U≥0.15 against Umax=1/6) on 12/12 tasks: C01, C02, C03, C04, C05, C06, S01, S02, S03, S04, S05, S06. Per-task point estimates identify tasks where verifier feedback helped or hurt relative to B0:

| Task | Domain | B0 U (A1/A2) | K V1:A1 | K V1:A2 | K V2:A1 | K V2:A2 |
|---|---|---:|---:|---:|---:|---:|
| C01 | code | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| C02 | code | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| C03 | code | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| C04 | code | 0.0000/0.1667 | 0.0000 | -0.1667 | 0.1667 | 0.0000 |
| C05 | code | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| C06 | code | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| S01 | state | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| S02 | state | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| S03 | state | 0.1250/0.1667 | -0.1250 | 0.0000 | 0.0417 | 0.0000 |
| S04 | state | 0.1667/0.1667 | -0.1667 | -0.1667 | -0.0417 | 0.0000 |
| S05 | state | 0.1667/0.1667 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| S06 | state | 0.1667/0.1667 | -0.0833 | -0.0833 | 0.0000 | 0.0000 |

`task_level_statistics.csv` contains the 96 task × cell rows; `analysis.json` contains per-task D1, D2, and I12.

## 7. Prespecified post-P3 decision tree

Branches can overlap. Applying the supplied Research Anchor 11 definitions:

- **A — No.** |I12| is below 0.02; the interaction CI crosses zero and no strict rank reversal occurred.
- **B — Yes.** D1/D2 point estimates are nonzero and effects vary by domain; no global rank reversal occurred.
- **C — Yes.** 12/12 tasks have B0 utility ≥0.15, within 0.0167 of Umax=1/6.
- **D — Yes.** D1 and D2 are both negative while |I12| is below 0.02.
- **E — Yes.** V1 has negative K for both actors; clean damage and collateral regression are observed.

Tasks, prompts, model IDs, temperature, JSON response format, and evaluation semantics stayed frozen throughout the run. Overall bootstrap uses 12 task clusters; domain estimates use 6 each, so domain and task findings are exploratory.
