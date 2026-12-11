# Manuscript v0.2 major-revision changelog

**Date:** 11 December 2026. **Scope:** offline analysis, audit, writing, plotting, and PDF compilation. No model API request was made. Frozen P2–P5 raw JSONL and the v0.1 TeX/PDF were preserved. The v0.1 canonical metrics were archived as P6_CANONICAL_METRICS_v0.1.json.

## Main changes

1. Rewrote the abstract around 36 tasks, 3,408 formal branches, A1 suppression replication, A2 non-replication, G3 completed invalid modifications, the evaluator replay, the unsupported global rank reversal, and the exact S4/S3-Matched decision identity.
2. Expanded references.bib from 6 to 30 source-checked academic entries, including RealCritic, FeedbackEval, the 2026 misleading-diagnostics and overcorrection papers, APR foundations, and empirical-method guidance.
3. Rebuilt Section 2 into four structured themes and a separate seven-dimension evidence matrix. The 2026 diagnostics study is explicitly credited with prior controlled evidence of misleading diagnoses.
4. Restored four-state buggy and two-state clean outcome definitions, the M3 probability decomposition, the conditional sensitivity threshold, and Proposition 1's algebraic proof in Section 3.
5. Reorganized Section 4 into eight subsections. It contains frozen model settings, all 36 task IDs, the sandbox/evaluator boundary, real C04 and S03/L3S03 traces, P2 CF-01–04, clustering units, and protocol deviations.
6. Added post-hoc 2,000-draw base-task cluster intervals and task distributions for G2, G3, and policy comparisons. E1 is shown as exact per-task results; E2 as exact single-task cells.
7. Added the complete static verifier performance table for P3, P5 calibration, and G1, including false-negative and false-positive rates and downstream false-negative actor-branch counts.
8. Audited G3 A1/F-Mixed branch by branch: 14 completed invalid edits, 34 other branches, 58 recorded damaged groups all on the 14 edits. Independent predicate replay finds only 20 failures. The difference of 38 comes from whole-task evaluator exception fallback. The original metric remains available; replay is sensitivity analysis.
9. Withdrawn the v0.1 hard/coupled group interpretation. There is no task-declared per-group hard flag; hard_violation is a branch-level any-damage flag. The requested 23/35 partition cannot be recovered from frozen definitions.
10. Created six versioned vector SVG/PDF figures in manuscript/figures_v02/ and nine versioned TeX tables in manuscript/tables_v02/. Existing v0.1 displays remain untouched.
11. Removed internal audit jargon and colored citation borders. Added EMSE-style declarations with human-author approval placeholders.
12. Updated the offline replication path to regenerate v0.2 displays and verify the expanded canonical metrics.

## Scientific interpretation changed

The omission result for A1 remains strong within G2. The commission result remains supported at the level of completed invalid edits, but the recorded 58-group magnitude cannot be treated as 58 independent failed invariants. S4 remains an interpretable decomposition, with no distinct selection advantage under its frozen plug-in estimator. The natural global rank-reversal hypothesis remains unsupported.

## Reproduction

Run python reanalysis.py inside VAC-Lab-Replication/ to recompute canonical metrics and both figure/table versions without model API calls. SUPPLEMENTARY_STATISTICAL_ANALYSIS.md and CHECK_GROUP_DEPENDENCY_AUDIT.md give the estimands, denominators, and replay details.
