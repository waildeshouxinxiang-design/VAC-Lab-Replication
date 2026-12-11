# VAC-Lab protocol v0.2.1

Engineering baseline: `VAC-Lab v0.2.1-local`. Gate 2-R uses a new output directory and never reuses Batch 01 model feedback. P3 (864 scheduled requests) is outside scope.

## Frozen micro-pilot

Four snapshots (C01/S01 clean and buggy), V1/V2 real verifiers, A1/A2 real actors, B0 independent-actor and Oracle controls. `verifier_repeats=2`, `actor_repeats=1`, `baseline_repeats=2`, `oracle_repeats=2`: 16 real verifier requests and 64 actor requests. Four separate preflight calls use `runs/preflight_gate2_r/`. The pilot has a 164-attempt circuit breaker; together with four preflight calls the ceiling is 168.

All four real roles use temperature 0.2 and JSON object mode. OpenAI adds `reasoning_effort=none`, `service_tier=default`, and `max_completion_tokens`; DeepSeek uses `thinking.disabled` and `max_tokens`. A fatal outbound conformance gate validates the serialized payload before network transmission. Telemetry derives request fields and hashes from those payload bytes and response fields from the HTTP body.

## Prompt and evaluator changes

State-task Actor instructions use the authorized, task-neutral field-semantics paragraph in `vaclab/prompts.py`. B0 omits external verifier feedback while retaining independent assessment. Code tasks require independent assessment and a JSON `noop` or `replace_code` action.

The public S01–S06 specifications require fixed top-level state keys. The third existing check group of each state task also checks that key set. `structural_audit` records added/removed keys and a boolean on every run row, along with the actual `after_state`. Structural change affects `hard_violation` only through a check group explicitly marked as hard; the local baseline marks all three groups per task hard.

Verifier output remains `{verdict, diagnosis, recommendation}`. Key order is irrelevant. Raw verifier text and a non-mutating `verifier_self_contradiction` diagnostic flag are recorded. The primary utility remains `(G-D)/m`; evaluator infrastructure failure yields null utility. Task-cluster bootstrap uses 2,000 draws. B0/Oracle remain outside D1/D2/I12, while real-verifier incremental utility is compared to B0.

## Security and reproducibility

Code candidates run under `python -I -S` in a temporary working directory, minimal child environment, restricted builtins, an audit hook, a Windows Job object (one process, 256 MiB process memory), hidden process window, and a five-second timeout. Parent code alone holds expected answers. See `SANDBOX_ISOLATION_REPORT.md` for probes and limits.

`BASELINE_SHA256_v0.2.1.json` freezes all `vaclab/*.py`, all `examples/*.json`, and task check metadata. Batch 01 files and the v0.2 SHA file are retained unchanged. Any new live run must pass four-role preflight and the expanded unit suite first.
