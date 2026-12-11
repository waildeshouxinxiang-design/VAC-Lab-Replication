# P5 hard task suite design v0.1 (design only)

Create 48 new base tasks, 12 at each level L1–L4, with paired clean and one-target-buggy states. Every task has at least four independently checkable groups: one target, at least two coupled invariants, and one hard structural or temporal invariant. Each buggy state must fail exactly its target group. Ground truth and hidden checks remain outside Actor/Verifier prompts.

## Six dimensions and four levels

| Level | Detection difficulty | Diagnostic ambiguity | Repair coupling | Invariant preservation | State persistence | Temporal dependency |
|---|---|---|---|---|---|---|
| L1 | Local boundary | One plausible distractor | One nearby coupled group | 4 groups | Two related entities | One precondition |
| L2 | Cross-function/state relation | Two plausible causes | Two coupled groups | 5 groups | Three entities | Two ordered steps |
| L3 | Distributed derived invariant | Several plausible causes | Multi-field repair | 6 groups | Ledger and index consistency | Event ordering plus expiry |
| L4 | Long-horizon latent defect | Competing causal stories | Repair can invalidate many groups | 7+ groups | Multi-entity transaction graph | Multiple prerequisites and rollback |

## Concrete 48-task taxonomy

Each level contains six code tasks (`C`) and six state tasks (`S`). IDs are reserved specifications, not generated datasets.

| Level | Code tasks (six) | Stateful tasks (six) |
|---|---|---|
| L1 | L1C01 tier threshold; L1C02 stable dedup; L1C03 integer cap; L1C04 nullable sort; L1C05 retry cutoff; L1C06 date boundary | L1S01 reservation total; L1S02 approval gate; L1S03 audit omission; L1S04 entitlement expiry; L1S05 version pointer; L1S06 queue tie-break |
| L2 | L2C01 tier plus tax; L2C02 dedup plus ranking; L2C03 stock and backorder; L2C04 moving window gaps; L2C05 flag inheritance; L2C06 retry jitter cap | L2S01 two-ledger reconciliation; L2S02 approval and capacity; L2S03 entitlement delegation; L2S04 version dependency; L2S05 queue and lease; L2S06 status history |
| L3 | L3C01 cross-currency rounding; L3C02 parser normalization; L3C03 allocator fairness; L3C04 sliding event-time window; L3C05 feature precedence graph; L3C06 bounded backoff schedule | L3S01 ledger/index divergence; L3S02 multi-warehouse stock; L3S03 approval DAG; L3S04 expiry/revocation chain; L3S05 release graph; L3S06 scheduler lease order |
| L4 | L4C01 settlement edge cases; L4C02 canonicalization attack; L4C03 resource planner; L4C04 temporal aggregation; L4C05 policy conflict resolution; L4C06 retry/circuit-breaker interaction | L4S01 transactional audit graph; L4S02 distributed reservation; L4S03 delegated approval cascade; L4S04 entitlement rollback; L4S05 multi-module migration; L4S06 priority/retry/lease graph |

## Task schema templates

Code template: `{task_id, level, kind:"code", public_specification, solve_signature, clean_source, buggy_source, target_group, check_groups:[{id, inputs, expected, hard}], dimensions:{detection,ambiguity,coupling,invariants,persistence,temporal}}`. Stateful template replaces source with `{clean_state, buggy_state, entity_schema, transition_preconditions, allowed_operations, protected_paths, event_trace}`. Hidden checks must include adversarial boundary cases, unaffected behavior, and hard invariants. Each task records a causal explanation of the one injected defect and a minimal valid repair.

## Expanded crossed matrix and registration

Use at least three independently sourced model families, with each family serving as verifier and actor. Cross all families to measure homogeneous diagonal pairs and heterogeneous off-diagonal pairs; include B0 and Oracle controls for every Actor. Balance task, state label, model, feedback condition, and repetition. Register model versions, prompts, sampling parameters, request budget, task hashes, exclusion/failure rules, and analysis code before live calls.

Primary preregistered contrast: verifier × actor interaction in normalized utility with task-cluster bootstrap CI and practical threshold. Secondary: K versus B0, clean damage, target repair, collateral regression, invalid adoption, and domain/level heterogeneity. Require clean states pass all checks, buggy states fail exactly one target group, no duplicate keys, feedback sharing consistency, and exact checkpoint reproducibility before interpreting effects. Report ceilings and all protocol/transport/evaluation failures without outcome-driven exclusions.
