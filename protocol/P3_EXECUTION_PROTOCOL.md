# P3 formal exploratory experiment — frozen execution protocol

Protocol version: 0.2.1. Engineering baseline: v0.2.1-local plus P3 infrastructure addendum. This document does not change the frozen tasks, prompts, check groups, model IDs, temperature, response format, or utility definition.

## Preconditions and boundaries

The native Windows AppContainer and Job isolation probes in `tests/test_windows_sandbox.py` must pass before any P3 API call. Both Python 3.11.9 and 3.14.4 test suites must pass. `BASELINE_SHA256_P3.json` must match at startup and after the run. The four-role synthetic preflight must record four HTTP 200 responses separately in `runs/preflight_p3/`. Prior calibration runs and `BASELINE_SHA256_v0.2.1.json` are immutable evidence.

## Frozen matrix

- Twelve base tasks, C01–C06 and S01–S06, each with clean and buggy snapshot: 24 snapshots.
- Independent real verifier feedback: V1 and V2, two repetitions per snapshot, 48 each, 96 API requests total. B0 and Oracle each contribute 96 local control feedback records, for 288 feedback records overall.
- Two actors, A1 and A2. Each of the eight verifier/control × actor cells has 96 branches (48 clean and 48 buggy): 768 actor API requests. The full schedule is 864 API requests.
- `verifier_repeats=2`, `actor_repeats=2`, `baseline_repeats=4`, `oracle_repeats=4`.
- Main-run HTTP attempt ceiling: 1,732. Four separate preflight calls make the combined ceiling 1,736. Durable attempt reservations are written before each HTTP request, including retries. Resume requires identical config and task hashes; reservations remain spent after an interrupted request.

## Estimands and analysis

All utility is normalized as `U=(G-D)/3`, where G counts repaired failing groups and D counts previously passing groups damaged. Clean-state damage, target repair, collateral regression, structural and hard-constraint violation, and six distinct failure fields are reported by cell. Static verdict accuracy uses independent `feedback.jsonl` records once per verifier, with clean specificity and buggy sensitivity. The actor repetition rows never increase its denominator.

The primary contrast is `I12=D1-D2`, where `D1=U(V1,A1)-U(V2,A1)` and `D2=U(V1,A2)-U(V2,A2)`. Secondary contrasts are D1, D2, strict rank reversal `D1*D2<0`, and incremental intervention utility `Kij=U(Vi,Aj)-U(B0,Aj)` for four real pairs. Report point estimates and percentile 95% confidence intervals from 2,000 bootstrap draws of **base tasks** with replacement, seed 1729. The practical threshold is `delta_practical=0.02` for `|I12|`. Decompose D1 and D2 into gained and damaged check-group components. Repeat cell and contrast analysis separately for code (six clusters) and state (six clusters), and report per-task cells and contrasts. These intervals are exploratory and cannot substitute for an independent task sample.

Also report verifier self-contradiction from independent feedback, downstream noop versus modification on contradictory fail feedback, and token/latency distributions by role and model family.

## Stopping and preservation rules

Stop before P3 if the OS isolation or preflight gate fails. During P3, stop on the durable HTTP attempt ceiling, baseline drift, or a nonrecoverable infrastructure error. A transient network interruption may be resumed with `--resume` under the same config and hashes. Do not stop because a task reaches the theoretical `Umax=1/6` ceiling, a K estimate is negative, or rank reversal is absent. Never mix preflight and formal run rows.

## Prespecified post-P3 decision tree

Branches may overlap. Classify only after the complete run and report the supporting estimates.

- **A — stable, practically meaningful interaction:** `|I12| >= 0.02` and nonaccidental stability under task-cluster resampling or strict rank reversal `D1*D2<0`. Next: analyze compatibility mechanisms and build an independent test set.
- **B — deployment utility differs, rank reversal unstable:** nonzero D1, D2, or I12 with divergence across code/state domains or tasks, without a globally consistent strict rank reversal. Next: study task dependence and feedback response mechanisms.
- **C — most tasks at ceiling:** most base tasks under B0 autonomous review approach or reach `Umax=1/6`, leaving limited room for verifier benefit. Next: study task difficulty and build an expanded task set.
- **D — performance distinction without clear interaction:** verifier or actor main effects exist, such as `D1 ≈ D2 ≠ 0`, while `|I12| < 0.02`. Next: retain the negative interaction result and reassess the compatibility hypothesis.
- **E — observable negative intervention return:** at least one real `Kij < 0`, or clean-state damage or collateral regression is observed. Next: investigate intervention cost and damage mechanisms.
