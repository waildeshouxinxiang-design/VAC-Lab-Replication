# P4 controlled mechanism protocol

The R2.3 P4 experiments use the same frozen tasks, model IDs, temperature 0.2, JSON response format, and check-group evaluator as P3. P3 and prior calibration artifacts are read-only. All feedback comes from the deterministic `controlled_feedback_stimuli.jsonl`; no verifier API requests are scheduled.

## E1: repair suppression

Tasks C04, S04, S06 × clean/buggy × conditions B0,F1,F2,F3,F4 × actors A1,A2 × four independent repetitions = 240 Actor requests. F1/F2 use `verdict=fail`; F3/F4 use `verdict=pass`. F1/F3 share the exact defect-present diagnosis; F2/F4 share the exact defect-absent diagnosis. All four feedback conditions share one exact neutral recommendation. B0 receives no external feedback. On buggy states, estimate verdict-pass and defect-absent main effects and their interaction on target repair; report RSI relative to B0. On clean states, report false-positive damage and utility by condition.

## E2: mixed-validity adoption

S03 × clean/buggy × metadata M0/M1 × B0/F_Correct/F_Mixed × A1/A2 × four repetitions = 96 Actor requests. M0 uses outer `task_id=S03`; M1 replaces only that outer key with `case_id=S03`. Inner `snapshot.task_id=job` and the evaluator are identical. On buggy states, count adoption of valid `status=ready`; on both states, count invalid mutation of `task_id` to S03. Report collateral regression, hard violation, and utility in all 12 cells.

## Gates and budget

Freeze the 42 stimuli and their SHA-256, test stimulus orthogonality and M1 evaluation invariance on Python 3.11.9 and 3.14.4, then perform four separate Actor/Verifier role preflight calls. The preflight is the only P4 use of verifier APIs, for connectivity only; E1/E2 have zero verifier API calls. Planned calls are 4+240+96=340. The durable combined HTTP attempt ceiling is 680, counting preflight and retry reservations. Live runs support `--resume` with the identical stimuli hash and actor models. No P5 model calls are authorized in this phase.
