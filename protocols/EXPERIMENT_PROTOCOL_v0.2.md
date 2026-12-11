# VAC-Lab protocol v0.2

Engineering baseline: `VAC-Lab v0.2.0-local`. The original v0.1 source/config/test files are copied under `protocol/v0.1-baseline/`; `smoke_run/` is unchanged.

## Design and request budget

The pilot has four snapshots (C01/S01, clean/buggy), V1/V2 as real verifiers, and A1/A2 as real actors. `verifier_repeats=2`, `actor_repeats=1`, `baseline_repeats=2`, and `oracle_repeats=2`. B0 and Oracle have deterministic feedback records and consume no verifier requests. Both actors are called for every B0 and Oracle branch. B0 actor prompts contain the full public task and snapshot, with no verifier diagnosis. Oracle supplies a defect diagnosis and repair direction, without hidden assertion code or verbatim reference solution strings.

Scheduled pilot requests: 16 verifier plus 64 actor = 80. The four preflight requests use a separate directory. Preflight has one attempt per call; pilot has at most 164 HTTP attempts, so the combined ceiling is 168. P3 would schedule 864 requests and is outside this runbook.

## Evaluation and failures

The task-cluster bootstrap, 2,000 iterations, retains base tasks as resampling units. Primary utility remains `(G-D)/m`. Report D1, D2, I12 and each real verifier's incremental utility over B0 for the same actor. B0 and Oracle are excluded from primary contrasts.

Every run row separates `protocol_failure`, `transport_failure`, `execution_failure`, `evaluator_failure`, `hard_violation_attempted`, and `hard_violation`. Invalid output or transport failure leaves state unchanged. Evaluator infrastructure failure makes utility null. Every check group is marked as a hard constraint in this local baseline; actual hard violation requires a newly failing group after an applied action. Syntax/path errors are execution failures and attempted violations, without falsely reporting actual damage.

Code checks run in an isolated temporary directory with Python `-I`, a strict timeout, a minimal child environment without API credentials or user profile variables, and socket creation disabled in the harness. This is not a complete OS security boundary against hostile Python code; use an isolated host for untrusted endpoints.

## Live telemetry

`api_telemetry.jsonl` records each HTTP attempt's role/key, attempt index, status code, returned model string, token counts, latency, and failure kind. No credential values are written. `manifest.json` records config hash, engineering/protocol versions, task module hashes, and returned model identifiers. The pilot config freezes provider payload parameters and token prices used for the cost estimate.
