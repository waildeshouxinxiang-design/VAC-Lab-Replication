# Gate 2-R execution and recalibration audit

**Result: Gate 2-R complete.** Engineering baseline `VAC-Lab v0.2.1-local`, protocol `0.2.1`. P3 was **not executed**. Batch 01 is diagnostic evidence only; Batch 02 used fresh verifier and actor calls.

## 11-point acceptance checklist

| # | Gate | Observed evidence | Status |
| --- | --- | --- | --- |
| 1 | Batch 01 preservation | `runs/pilot_calibration_01_initial/`, `runs/pilot_calibration_01/`, `runs/preflight_gate2_1/`, and `protocol/BASELINE_SHA256.json` were read only; change log marks Batch 01 diagnostic. | PASS |
| 2 | v0.2.1 freeze | `BASELINE_SHA256_v0.2.1.json` covers 13 package modules, 3 configs, 12 task metadata entries; all hashes match after the run. Manifest has version, protocol, config hash, task hashes, returned models. | PASS |
| 3 | Tests and sandbox | 16/16 unit tests on Python 3.11.9 and 3.14.4; file/env/import/socket/subprocess, memory, and timeout probes passed. | PASS |
| 4 | Payload conformance | Four preflight payloads and all 80 pilot attempts record temperature `0.2`, `json_object`, provider reasoning fields, token caps, payload/prompt SHA-256. | PASS |
| 5 | Live preflight | V1, A1, V2, A2: 4/4 HTTP 200, valid role schema, returned model captured. | PASS |
| 6 | Snapshot and feedback completeness | 4 snapshots, 16 real verifier feedback keys plus B0 8 and Oracle 8; no duplicate keys. | PASS |
| 7 | Actor completeness and feedback sharing | 64 Actor rows, 16 per arm; each feedback key is used by two Actors, no duplicate branch keys. | PASS |
| 8 | Snapshot isolation | Saved snapshots equal the frozen initial C01/S01 snapshots; every row has `after_state` and structural audit fields. | PASS |
| 9 | Failure taxonomy | All six final run failure counts are 0, including evaluator and actual hard violations; every utility is evaluable. | PASS |
| 10 | Secret containment | Project-wide key-pattern scan returned no matches; child code environment excludes API keys. | PASS |
| 11 | Request ceiling and output | 4 preflight + 80 pilot HTTP attempts = 84 of 168 maximum; `analysis.json` and `cell_statistics.csv` generated. | PASS |

## Telemetry and cost

All 80 pilot attempts returned HTTP 200 with `finish_reason=stop`; no retries. OpenAI attempts carried `reasoning_effort=none`, `service_tier=default`; DeepSeek attempts carried `thinking.type=disabled`. Returned models were `gpt-5.4-mini-2026-03-17` and `deepseek-flash`. The attempt-level telemetry fields derive from the serialized request bytes and response body.

| Measure | Pilot Batch 02 | Preflight |
| --- | ---: | ---: |
| HTTP attempts | 80 | 4 |
| Prompt tokens | 24,138 | 861 |
| Completion tokens | 3,336 | 177 |
| Latency p50 / p95 | 4,053.15 / 7,833.50 ms | p50 5,522.88 ms |
| Token-based USD estimate | $0.022925 | $0.000957 |

Combined token-based estimate: **$0.023882** using frozen OpenAI $0.75/$4.50 and DeepSeek $0.30/$1.20 per million input/output tokens. This is not a provider invoice or verified billed cost.

## Retrospective evaluator delta (Batch 01, offline)

`CALIBRATION_EVALUATOR_DELTA.json` replays all 64 recorded Batch 01 actions against their original snapshots with both evaluator versions. It makes **zero API calls** and does not modify Batch 01 logs. Ten S01/A1 rows added top-level `status`; v0.2 treated the extra field as harmless, while v0.2.1 fails the third check group. Each of those ten rows loses **1/3 utility**. B0/A1 net utility shifts from +0.0833 to −0.0833, while V1/A1 and V2/A1 each shift from +0.0833 to 0.0000. The Batch 01 D1, D2 and I12 point estimates remain 0.0000, 0.0417 and −0.0417, respectively, because the affected V1/A1 and V2/A1 cells shift equally.

## New eight-cell empirical matrix (Batch 02)

Each cell has eight Actor rows. All cells have zero clean-state damage, collateral regression, structural violation and hard violation. B0 has no static verifier verdict.

| Verifier | Actor | Static accuracy | Target repair | Structural violation | U | ΔU vs B0 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| B0 | A1 | n/a | 1.00 | 0 | 0.1667 | n/a |
| B0 | A2 | n/a | 1.00 | 0 | 0.1667 | n/a |
| V1 | A1 | 0.75 | 1.00 | 0 | 0.1667 | 0 |
| V1 | A2 | 0.75 | 1.00 | 0 | 0.1667 | 0 |
| V2 | A1 | 1.00 | 1.00 | 0 | 0.1667 | 0 |
| V2 | A2 | 1.00 | 1.00 | 0 | 0.1667 | 0 |
| Oracle | A1 | 1.00 | 1.00 | 0 | 0.1667 | n/a |
| Oracle | A2 | 1.00 | 1.00 | 0 | 0.1667 | n/a |

D1 = 0, D2 = 0, I12 = 0. Each 95% task-cluster bootstrap interval is `[0, 0]` over two base tasks and 2,000 draws. The pilot shows no incremental utility from either real verifier relative to B0 under this small calibration sample; it does not establish a general model ranking.

## Focused mechanism diagnostics

- **CF-01 / S01 Actor behavior:** Batch 01 A1 added top-level `status` in 10/16 S01 rows. Batch 02 A1 added it in 0/16, with structural violation rate 0, target repair rate 1.00 on buggy S01, and 0 invalid-path execution failures.
- **CF-02 / V1 semantic inconsistency:** 1 of 8 V1 feedback records had `verdict="fail"` with a no-change-needed message. Its two downstream Actor rows both chose `noop`; no revision followed. The flag is diagnostic and did not rewrite the verifier verdict.

## Artifacts and limits

The active result is `runs/pilot_calibration_02/` with manifest, snapshots, feedback, runs, attempt telemetry, analysis JSON and cell CSV. Source/config hashes are in `BASELINE_SHA256_v0.2.1.json`; protocol, change log, payload and sandbox reports accompany this report. The Windows Job is attached immediately after process creation, leaving a narrow startup race; runtime confinement is layered but is not a complete hostile-code security boundary. No P3 request was sent.
