# Gate 2 execution and calibration audit

Engineering baseline: **VAC-Lab v0.2.0-local**; protocol: **0.2**. Gate 2 micro-pilot completed. **P3 was not run.**

The first pilot pass revealed that inherited Oracle feedback contained an exact replacement snippet. Its full artifacts are archived at `runs/pilot_calibration_01_initial/`. Oracle feedback was changed to prose diagnosis and repair direction, and only its 16 Actor branches were rerun in the active `runs/pilot_calibration_01/`. The active feedback and run rows contain the corrected Oracle arm. The active `api_telemetry.jsonl` deliberately retains all original and corrective HTTP attempts for spend accountability.

## Gate 2.3 audit (11 points)

| Check | Observed result | Status |
| --- | --- | --- |
| 1. Version/config freeze | Manifest: `VAC-Lab v0.2.0-local`, protocol `0.2`, config SHA-256, task module hashes, returned model identifiers | PASS |
| 2. Snapshot completeness | 4 (C01/S01 × clean/buggy) | PASS |
| 3. Real verifier feedback keys | 16: V1 8, V2 8 | PASS |
| 4. Control feedback keys | 16: B0 8, Oracle 8; zero control Verifier API requests | PASS |
| 5. Actor branch keys | 64: 16 per verifier/control arm, A1 32 and A2 32 | PASS |
| 6. Duplicate keys | 0 feedback, 0 actor | PASS |
| 7. Snapshot contamination | 0; saved snapshots equal frozen initial snapshots | PASS |
| 8. Cross-actor feedback sharing | 32/32 feedback keys referenced by exactly two Actor rows | PASS |
| 9. Evaluator infrastructure failures | 0; all 64 utilities evaluable | PASS |
| 10. Credential leakage | 0 key-pattern matches in workspace files, including logs and reports | PASS |
| 11. Failure taxonomy and budget | All six terminal run failure counts 0; two transport attempts retried successfully; 5 preflight + 98 pilot = 103 HTTP attempts, below 168 | PASS |

The corrected Oracle recommendations contain no verbatim code or patch JSON. B0 Actor prompts omit verifier feedback while still calling live Actors. The final row-level protocol compliance rate is 100%; it does not hide the two transport-level retries.

## Live telemetry and cost

| Measure | Observed |
| --- | ---: |
| Scheduled pilot API requests | 80 (16 Verifier, 64 Actor) |
| Actual pilot HTTP attempts | 98 (80 initial scheduled, 2 retries, 16 corrective Oracle Actor calls) |
| Preflight HTTP attempts | 5 (four roles; A1 repeated once after a schema failure) |
| Pilot HTTP 200 / transport failures | 96 / 2 |
| Pilot prompt / completion tokens | 23,786 / 3,708 |
| Pilot latency p50 / p95 per HTTP attempt | 4,444.89 / 8,971.46 ms |
| Pilot token-based USD estimate | $0.024294 |
| Preflight token-based USD estimate | $0.001013 |
| Total token-based USD estimate | $0.025307 |
| Prior baseline estimate | $1.18 (different matrix; not a billing observation) |

Cost applies the frozen peak-bound rates: OpenAI input/output $0.75/$4.50 per million tokens; DeepSeek $0.30/$1.20. It includes corrective and retried attempts. Provider invoices were not inspected. Returned model strings: `gpt-5.4-mini-2026-03-17`, `deepseek-flash`.

## Eight-cell empirical matrix

Each cell has 8 Actor rows. Rates below use final corrected branches. `U` is normalized net gain; `ΔU` compares each real verifier with B0 for the same Actor.

| Verifier | Actor | Verdict accuracy | Target repair | Clean damage | Collateral regression | U | Hard violation | ΔU |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | A1 | n/a | 0.50 | 0 | 0 | 0.0833 | 0 | n/a |
| B0 | A2 | n/a | 1.00 | 0 | 0 | 0.1667 | 0 | n/a |
| V1 | A1 | 0.75 | 0.50 | 0 | 0 | 0.0833 | 0 | 0 |
| V1 | A2 | 0.75 | 1.00 | 0 | 0 | 0.1667 | 0 | 0 |
| V2 | A1 | 1.00 | 0.50 | 0 | 0 | 0.0833 | 0 | 0 |
| V2 | A2 | 1.00 | 0.75 | 0 | 0 | 0.1250 | 0 | -0.0417 |
| Oracle | A1 | 1.00 | 0.50 | 0 | 0 | 0.0833 | 0 | n/a |
| Oracle | A2 | 1.00 | 1.00 | 0 | 0 | 0.1667 | 0 | n/a |

Primary task-cluster bootstrap (2 base tasks, 2,000 iterations): D1 = 0.0000, 95% CI [0, 0]; D2 = 0.0417, CI [0, 0.0833]; I12 = -0.0417, CI [-0.0833, 0]. These exploratory pilot estimates do not establish the P3 hypothesis. No damage occurred in final branches, so the observed difference is from target repair gain rather than collateral damage.

## Delivery and limits

The final active run contains `manifest.json`, `snapshots.jsonl`, `feedback.jsonl`, `runs.jsonl`, `api_telemetry.jsonl`, `analysis.json`, and `cell_statistics.csv`. The original v0.1 source/config/test copies and `smoke_run/` were preserved. The code evaluator uses an isolated process and blocked sockets, but its Python harness is not an OS security sandbox. No P3 request was sent.
