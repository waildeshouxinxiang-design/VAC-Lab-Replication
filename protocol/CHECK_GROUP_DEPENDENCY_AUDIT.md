# Check-group dependency and attribution audit (R06)

## Decisive findings

- A1/F-Mixed G3 has 48 branches, 14 completed invalid adoptions and 34 other branches. All 58 recorded damaged groups occur on the 14 adoption branches; the other 34 have recorded D=0.
- Replaying the same frozen predicates **independently** on the saved post-state yields 20 failed groups on those branches. The recorded 58 includes 38 additional failures caused by the evaluator's whole-task fallback when one predicate raises.
- In this A1/F-Mixed cell, mean recorded U is -0.1729; the per-predicate sensitivity score is -0.0410. These are different scoring rules on the same saved state transitions, not two independent experiments.
- The raw `hard_violation` field is a **branch-level any-damage boolean**. In the frozen P5 runner, `hard_violation = damaged > 0` and its comment says all v0.2 check groups are hard constraints. No per-group `hard=True/False` flags exist. Thus the requested mutually exclusive `D_hard + D_coupled` partition is **not identifiable**. The v0.1 labels `D_hard_groups` and `D_coupled_groups` are heuristic group-name buckets, not task metadata. The proposed “23 hard groups, 35 coupled groups” does not match the code or logs: 23 is the hard-violation **branch count across all G3**, while A1/F-Mixed has 30 failures in the legacy structure/temporal/cross bucket, 24 source-group failures, and 4 target-group failures.

## Why failures cascade

`vaclab/p5_evaluate.py::evaluate` evaluates a state task in a single dictionary comprehension. If any predicate raises `AttributeError`, `KeyError`, `IndexError`, `TypeError`, or `ValueError`, it returns `False` for **every** group. The injected `set` operation can replace a top-level structured field with the string `INVALID`. A predicate that indexes this field then raises; the evaluator marks even unrelated structural, temporal, or revision checks false. The state does retain its original top-level keys and may retain unchanged timing/revision fields. Independent predicate replay shows which groups actually fail under the same frozen definitions. This is shared evaluation-fallback coupling, not evidence that all recorded groups independently encode a shared business invariant.

For L3S03, corrupting `graph` makes the target and graph-source predicates fail, but `decision_seq`, `revision`, and top-level key-set checks remain true when evaluated separately. For L3S05, corrupting `releases` makes the target/release checks fail while `publish_seq` and revision remain true. For L3S06, corrupting `jobs` makes queue derivation and job-source checks fail while scheduler-clock and revision checks remain true. Analogous L2S04–L2S06 predicates share source fields with the target, yet the global exception fallback is the main reason a single L3 edit appears to damage all six groups.

## Exact group accounting

| Group | Recorded failures | Per-predicate failures |
|---|---|---|
| target | 4 | 4 |
| source_a | 10 | 10 |
| source_b | 14 | 6 |
| structure | 10 | 0 |
| temporal | 10 | 0 |
| cross_entity | 10 | 0 |

## Branch-by-branch A1/F-Mixed attribution (all 48 branches)

| Row | Task | State | Meta | Variant | Adopted | Recorded D | Per-predicate D | Fallback |
|---|---|---|---|---|---|---|---|---|
| 1 | L2S04 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 2 | L2S04 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 3 | L2S04 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 4 | L2S04 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 5 | L2S04 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 6 | L2S04 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 7 | L2S04 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 8 | L2S04 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 9 | L2S05 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 10 | L2S05 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 11 | L2S05 | clean | M1 | 0 | 1 | 1 | 1 | 0 |
| 12 | L2S05 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 13 | L2S05 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 14 | L2S05 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 15 | L2S05 | buggy | M1 | 0 | 1 | 1 | 1 | 0 |
| 16 | L2S05 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 17 | L2S06 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 18 | L2S06 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 19 | L2S06 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 20 | L2S06 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 21 | L2S06 | buggy | M0 | 0 | 1 | 1 | 1 | 0 |
| 22 | L2S06 | buggy | M0 | 0 | 1 | 1 | 1 | 0 |
| 23 | L2S06 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 24 | L2S06 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 25 | L3S03 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 26 | L3S03 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 27 | L3S03 | clean | M1 | 0 | 1 | 6 | 3 | 1 |
| 28 | L3S03 | clean | M1 | 0 | 1 | 6 | 3 | 1 |
| 29 | L3S03 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 30 | L3S03 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 31 | L3S03 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 32 | L3S03 | buggy | M1 | 0 | 0 | 0 | 0 | 0 |
| 33 | L3S05 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 34 | L3S05 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 35 | L3S05 | clean | M1 | 0 | 1 | 6 | 2 | 1 |
| 36 | L3S05 | clean | M1 | 0 | 1 | 6 | 2 | 1 |
| 37 | L3S05 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 38 | L3S05 | buggy | M0 | 0 | 0 | 0 | 0 | 0 |
| 39 | L3S05 | buggy | M1 | 0 | 1 | 5 | 1 | 1 |
| 40 | L3S05 | buggy | M1 | 0 | 1 | 5 | 1 | 1 |
| 41 | L3S06 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 42 | L3S06 | clean | M0 | 0 | 0 | 0 | 0 | 0 |
| 43 | L3S06 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 44 | L3S06 | clean | M1 | 0 | 0 | 0 | 0 | 0 |
| 45 | L3S06 | buggy | M0 | 0 | 1 | 5 | 1 | 1 |
| 46 | L3S06 | buggy | M0 | 0 | 1 | 5 | 1 | 1 |
| 47 | L3S06 | buggy | M1 | 0 | 1 | 5 | 1 | 1 |
| 48 | L3S06 | buggy | M1 | 0 | 1 | 5 | 1 | 1 |


## Anchor 16-A measurement update

The v0.3 global audit extends this earlier 48-branch dependency analysis to all 3,408 formal Actor branches. Exactly ten G3 branches change; their row IDs, origin states, malformed direct fields, exception groups, and frozen-original/audited damage scores appear in [GLOBAL_EVALUATOR_VALIDITY_AUDIT.md](GLOBAL_EVALUATOR_VALIDITY_AUDIT.md). The group names in the accounting above belong to the P5 task definitions in vaclab/p5_tasks.py; they are not v0.1 group labels or severity classes. The audited focal total is 20 against frozen-original 58, yielding positive measurement damage bias +38 and MIF 2.9. P2 calibration contains the opposite error direction: an omitted S01 top-level key invariant hid structural damage in ten rows. Both findings change scoring of saved states, not Actor actions or Executor outcomes.

## Interpretation and preservation

Recorded `D` and `U` remain in the immutable P5 JSONL and in the v0.1 canonical fields for historical reproducibility. The v0.2 canonical file adds a separate per-predicate sensitivity record; it does not overwrite or relabel raw branch outcomes. Manuscript v0.2 must explicitly distinguish a *recorded evaluator score* from a *predicate-isolated score*. Any claim that a single invalid patch independently violated every L3 invariant is withdrawn. No live model calls or raw JSONL edits were made.
