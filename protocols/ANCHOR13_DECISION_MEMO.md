# Research Anchor 13 — P4 report review and next-stage recommendation

## Decision

**Recommend Option A first: instantiate and validate an independent hard-task set, starting with L2–L3.** The P3/P4 results establish concrete mechanisms on the current tasks, but B0 reaches the balanced task-cell utility ceiling on all 12 base tasks for at least one actor, and E2 uses only S03 with four calls per cell. An independent set is the most direct test of whether the mechanism and any benefit-aware verifier selection rule generalize. P6 manuscript drafting can proceed using the existing data as exploratory evidence; claims about broad deployment or family-level effects should wait for the independent set.

This memo authorizes no P5 API calls. Freeze task definitions, hidden checks, model roster, sampling order, budget, and stopping rules before any live expansion.

## Verified P4 claims

- E1 has 240 unique Actor branches; E2 has 96. The four preflight attempts and 336 experiment attempts all logged HTTP 200. Estimated E1+E2 spend is $0.093215.
- E2 raw actions support the attempted/completed distinction. Under M1/F_Mixed, A1 attempted invalid `task_id=S03` changes in all 4 buggy and all 4 clean calls. Four buggy and one clean action failed execution because the emitted path used `snapshot` as an extra prefix; completed invalid changes are 0/4 buggy and 3/4 clean. Under M0/F_Mixed, A1 completed 4/4 invalid changes on each state. A2 completed 4/4 on clean M0 and 1/4 on clean M1.
- P4-A M3 identity residual is below 3e-17. LOTO excluding S03 changes I12 from -0.010417 to +0.003788; excluding S04 gives -0.015152.

## Corrections before external submission

1. **Stimulus validity labels:** `controlled_feedback_stimuli.jsonl` has 42 deterministic stimuli and their feedback text, but it does **not** contain explicit per-instruction `v_i` fields. The report's claim that those labels are in the frozen file should be revised. The intended validity of the E2 instructions is specified in `P4_EXPERIMENT_PROTOCOL.md` and in the audit interpretation; adding labels now would change the frozen stimulus hash. If machine-readable labels are needed, create a separate derived annotation file with its own hash and provenance.
2. **P3 preservation evidence:** `BASELINE_SHA256_P4.json` stores the SHA-256 of `BASELINE_SHA256_P3.json`, not a pre/post checksum inventory of every file in `runs/p3_exp_01/`. The original P3 data was read during P4 and not intentionally rewritten, but the available hash registry alone cannot prove that the entire run directory was byte-identical before and after. Phrase the claim at the level supported by recorded evidence.
3. **Bootstrap agreement:** Feedback-source bootstrap gives I12 95% CI `[-0.034722, 0.006944]`; task-cluster bootstrap gives `[-0.041667, 0.010417]`. Both include zero. For D2, however, feedback-source CI `[-0.062500, -0.006944]` excludes zero while task-cluster CI `[-0.069444, 0]` reaches zero. Say the primary interaction conclusion agrees; do not claim the two procedures are completely identical in inference. The task-cluster interval is more relevant for generalization to new tasks.
4. **Causal scope:** E1 and E2 use fixed, sequential stimulus order and selected tasks. The controlled contrasts isolate prompt-field differences within this run, but order/provider drift and small task coverage limit broader causal and population claims. Replace phrases such as “proved the mechanism” with “supports the mechanism in these controlled conditions.”
5. **Evidence totals:** P2 calibration branches, P3 exploratory branches, and P4 controlled branches serve different purposes. The quoted aggregate of 1,232 Actor branches is an activity count, not 1,232 independent task replications or a confirmatory sample.

## Concrete P5 gate

1. Instantiate a small L2–L3 subset from `HARD_TASK_SUITE_DESIGN_v0.1.md`, with fresh task IDs and at least four independent check groups per task. Freeze one-target-buggy and clean snapshots only after each passes the same 0/1 failing-group invariant used in P3.
2. Include multiple task families and both code/state tasks. Measure B0 ceiling prevalence in an offline/mock rehearsal; choose difficulty based on preregistered thresholds rather than observed verifier advantage.
3. Randomize or counterbalance stimulus and Actor call order. Preserve independent repeats and task-level clustering. Add explicit machine-readable instruction-validity annotations separately from the immutable feedback prompt text.
4. Register a held-out test set for H-R2.3 verifier selection, the calibration/test split, regret metric, family cross, cost model, and HTTP ceiling before any live call. Compare a selection policy with B0, fixed-verifier policies, and Oracle under the same Actor/task distribution.
5. Require the existing AppContainer/Job probes, frozen hashes, unique-key/feedback-sharing checks, credential scan, and live preflight. Stop at the registered attempt ceiling.

The current data justify the paper's phenomenon and mechanism sections as exploratory results. The independent task gate is needed before a claim that a benefit-aware policy improves deployment across tasks or model families.
