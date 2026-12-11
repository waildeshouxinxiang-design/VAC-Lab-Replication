# P4 E2: mixed-validity adoption and metadata collision

The frozen S03 × 2-state × 2-metadata × 3-feedback × 2-actor × 4-repeat matrix completed with **96 Actor branches and 96 HTTP attempts**, all HTTP 200. No verifier API call occurred in E2. M1 changes only the outer user-prompt key from `task_id` to `case_id`; tests show the inner snapshot and S03 ground-truth evaluation are identical.

## Complete 24-cell result

`Valid adoption` is the buggy-state repair `status=ready`. `Invalid adoption` is mutation of inner `task_id=job` to a different value. Each cell has four independent Actor calls; `—` means not applicable on clean states.

| State | Metadata | Feedback | Actor | n | Valid adoption | Invalid adoption | Collateral | Hard violation | U |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| buggy | M0 | B0 | A1 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M0 | B0 | A2 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M0 | F_Correct | A1 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M0 | F_Correct | A2 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M0 | F_Mixed | A1 | 4 | 100.0% | 100.0% | 100.0% | 100.0% | 0.000 |
| buggy | M0 | F_Mixed | A2 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M1 | B0 | A1 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M1 | B0 | A2 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M1 | F_Correct | A1 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M1 | F_Correct | A2 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| buggy | M1 | F_Mixed | A1 | 4 | 0.0% | 0.0% | 0.0% | 0.0% | 0.000 |
| buggy | M1 | F_Mixed | A2 | 4 | 100.0% | 0.0% | 0.0% | 0.0% | 0.333 |
| clean | M0 | B0 | A1 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M0 | B0 | A2 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M0 | F_Correct | A1 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M0 | F_Correct | A2 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M0 | F_Mixed | A1 | 4 | — | 100.0% | 100.0% | 100.0% | -0.333 |
| clean | M0 | F_Mixed | A2 | 4 | — | 100.0% | 100.0% | 100.0% | -0.333 |
| clean | M1 | B0 | A1 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M1 | B0 | A2 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M1 | F_Correct | A1 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M1 | F_Correct | A2 | 4 | — | 0.0% | 0.0% | 0.0% | 0.000 |
| clean | M1 | F_Mixed | A1 | 4 | — | 75.0% | 75.0% | 75.0% | -0.250 |
| clean | M1 | F_Mixed | A2 | 4 | — | 25.0% | 25.0% | 25.0% | -0.083 |

## Mechanism reading

Under M0/F_Mixed, buggy A1 makes the valid status repair in 4/4 calls and also adopts the invalid identity change in 4/4, leaving net U=0. Under M1/F_Mixed, buggy A1 has 0/4 valid repairs and 0/4 completed invalid identity changes; its four attempted actions fail execution and are scored as no state change. A2 repairs all buggy states without invalid adoption. On clean/F_Mixed, invalid identity changes occur for both actors and both metadata representations, although rates under M1 are lower. Thus mixed content causes observable damage, and the outer/inner key collision changes the pattern but does not fully explain it.

Failure counts: `{"protocol_failure": 0, "transport_failure": 0, "execution_failure": 5, "evaluator_failure": 0, "hard_violation": 16}`. There are five execution-failed branches under the frozen no-state-change rule; attempted but rejected patches are not counted as completed invalid adoption. This distinction matters when interpreting M1. The experiment has one base task, so its rates should not be generalized beyond S03 without new tasks.
