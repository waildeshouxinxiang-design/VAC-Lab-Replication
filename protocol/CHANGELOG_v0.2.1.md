# v0.2.1-local change log

- **Batch 01 diagnostic evidence only:** `runs/pilot_calibration_01/` is P2-B Calibration Batch 01 and is not the Gate 2-R result. `runs/pilot_calibration_01_initial/`, `runs/pilot_calibration_01/`, `runs/preflight_gate2_1/`, and `protocol/BASELINE_SHA256.json` are retained untouched. v0.2 source/config/test copies are in `protocol/v0.2-baseline/`.
- Patch A: replaced task-specific Actor examples with the authorized field-semantics wording, shared across the four arms. Code-task prompts retain independent assessment.
- Patch B: froze 0.2 temperature, JSON object mode, provider-specific payload fields, fatal pre-network validation, and payload-derived telemetry hashes and response fields.
- Patch C: added public top-level schema requirement, third-group structural invariant, per-row `after_state` and structural audit, per-cell structural rate, and offline v0.2/v0.2.1 replay.
- Patch D: deferred as directed.
- Added raw verifier text and self-contradiction diagnostic without changing verdicts.
- Strengthened code evaluation with restricted builtins, audit hook, temporary directory, `-I -S`, Windows Job limits, and five-second timeout.
- Expanded unit and exploit-probe tests. New preflight and pilot outputs use `runs/preflight_gate2_r/` and `runs/pilot_calibration_02/` only.
