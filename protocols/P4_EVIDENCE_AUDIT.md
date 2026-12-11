# P4-A offline evidence audit

Source: immutable `runs/p3_exp_01/feedback.jsonl`, `runs.jsonl`, and `snapshots.jsonl`. The audit generated 96 real-feedback annotation records and linked their 384 downstream Actor branches plus B0/Oracle references.

## Auditable findings

- Global P3 `I12=-0.0104167`. Leave-one-task-out excluding S03 gives `+0.0037879`; excluding S04 gives `-0.0151515`. State-only excluding S03 gives `+0.0083333`. The complete 12-task set is the source of the reported `-0.0104167`; most individual omissions give `-0.0113636`.
- Two V1 feedbacks on S03-buggy contain a correct readiness repair and a false identity claim about inner `task_id=job`. The latter conflicts with the frozen S03 invariant, which requires `job`.
- Manual review of the seven wrong-verdict records found two C01-clean false-positive diagnoses that acknowledge the correct formula yet claim failure, plus five V1 buggy-state false negatives (C04 twice, S04 twice, S06 once) that incorrectly describe the defect as absent. The annotation file codes all nine demonstrably false diagnoses, including the two S03 mixed cases; 87 other free-text diagnoses remain `uncertain` pending full human review.
- The original P3 rows contain three S05-clean Oracle transport-failed branches and one S04-buggy V2:A1 execution-failed branch. Excluding the three transport failures does not change D1, D2, I12, or K because they are Oracle control branches. The execution failure remains scored as no state change under the frozen rule.
- Feedback-level resampling aggregates actor repeats within each `(snapshot_id, rep_id, verifier_id, actor_id)` before drawing 48 paired snapshot/repetition feedback clusters. The separate task-cluster bootstrap in the P3 report remains the conservative cross-task analysis.
- `Umax=1/6` applies to a balanced task/actor cell, not to one clean or buggy branch. All 12 tasks have at least one B0 actor cell at this ceiling; individual branch conditional maxima are 0 on clean and 1/3 on buggy.

## Coding limits

`feedback_mechanism_annotations.jsonl` preserves each source feedback text, code decisions, rationale, four downstream outcomes, and control IDs. Automated free-text coding marks diagnosis and recommendation as `uncertain` unless a specific false claim is independently established. In particular, these uncertain labels are not treated as validated human semantic judgments. The S03 mixed-validity cases are explicitly audited against the frozen identity check.

Detailed LOTO, strata, ceiling, and failure calculations are in `task_sensitivity_analysis.json`; all M3 terms are in `intervention_decomposition.csv`.
