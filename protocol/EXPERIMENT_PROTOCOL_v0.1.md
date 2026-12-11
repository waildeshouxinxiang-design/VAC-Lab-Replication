# VAC-Lab experimental protocol v0.1

## Frozen units and intervention

Twelve base tasks generate one clean and one buggy snapshot each. Every task has at least three hidden check groups. A buggy snapshot fails exactly one target group. A trial is a single verifier judgment followed by one optional actor revision on a deep copied branch. No iterative agent loop is used.

For each `(snapshot_id, verifier_id, rep_id)`, one verifier response is written to `feedback.jsonl` and reused for every actor and actor repetition. Actor branch rows are keyed by `(snapshot_id, verifier_id, actor_id, rep_id, actor_rep_id)`. Output directories freeze the full config hash in `manifest.json`.

Verifiers receive the public task specification and snapshot only. Actors receive those plus verifier feedback. State labels, target group names, and check assertions are never included in model prompts. Oracle is a distinct control that may inspect hidden evaluator outcomes; it must not appear in the two-verifier primary contrast.

## Outcome

For each branch, `G` counts check groups changing `0 → 1`, `D` counts groups changing `1 → 0`, and `m` is the task's check-group count. Primary utility is `(G-D)/m`. Tokens and latency are separate telemetry and do not enter utility. A protocol or action error is recorded; no revision is applied to that branch.

Static verdict accuracy, target repair, clean-state damage, buggy-state collateral regression, net gain, and hard violation are summarized by verifier–actor cell. Hard violation is any protocol/action failure or damage to a previously passing check group.

## Inference

The primary analysis uses 2,000 deterministic bootstrap iterations at the **base-task** cluster level. Within each sampled task, both snapshots and all repetitions remain grouped. The contrasts are `D1 = U(V1,A1)-U(V2,A1)`, `D2 = U(V1,A2)-U(V2,A2)`, and `I12 = D1-D2`. The mock model is a deterministic plumbing check; its intervals are not empirical model findings.

`analysis.json` also decomposes D1 and D2 into task-averaged `G/m` and `D/m` differences and flags a rank reversal when the two net contrasts have opposite signs.

## Gates

Gate 1 requires Python >=3.10, passing tests, 24 snapshots, 48 feedback rows, 288 run rows, and both analysis artifacts. Gate 2 requires a 4-snapshot live micro-pilot, no unhandled exceptions, >=95% final protocol compliance, and checked token/latency telemetry. P3 live execution starts only after Gate 2 passes.
