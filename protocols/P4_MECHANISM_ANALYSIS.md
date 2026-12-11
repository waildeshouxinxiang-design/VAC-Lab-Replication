# P4 empirical mechanism analysis

Research line **R2.3 — Verifier-Induced Intervention Failure**. P4-A audited the immutable P3 record; E1 and E2 then used frozen deterministic feedback. Across both controlled experiments, **336/336 scheduled Actor calls completed**; four separate preflight calls also returned HTTP 200. Total logged and reserved attempts were **340/680**, with no retries. Combined E1/E2 estimated provider spend was **$0.093215**.

## M1: repair suppression

P3 V1 false-negative `pass` feedback had `r_F=0` for both actors, versus B0 buggy repair rates of 0.9167 (A1) and 1.0000 (A2). E1 orthogonally varied verdict and diagnosis with an identical neutral recommendation. A1's defect-absent diagnosis main effect was -0.9583; A2's was -0.3333. F3 (pass + defect-present) preserved 100% repair for both actors, whereas F4 (pass + defect-absent) reduced A1 to 0% and A2 to 33.3%. The binary pass verdict alone therefore does not explain all suppression in this selected set.

## M2: valid and invalid adoption

P3 S03 V1 has two feedback sources with a correct status repair plus an invalid identity claim. E2 directly varied feedback validity and metadata naming. M0/F_Mixed/buggy A1 adopted both instructions in every completed call, yielding zero net utility. M1 removed the outer/inner `task_id` key collision, yet mixed feedback still caused clean-state invalid identity changes and A1 execution failures on buggy states. Both content validity and prompt representation affect downstream behavior; one cannot attribute all damage solely to the key collision.

## M3: deployment benefit

The exact P3 decomposition is in `intervention_decomposition.csv`: V1:A1 K=-0.03125 consists of repair loss -0.020833 and added damage -0.010417; V1:A2 K=-0.034722 is entirely repair loss. V2:A1 K=+0.013889; V2:A2 K=0. LOTO excluding S03 reverses I12 from -0.010417 to +0.003788. The task-cluster sensitivity and feedback-source bootstrap are in `task_sensitivity_analysis.json`. The P3 B0 ceiling leaves little positive K headroom on most tasks.

## Limits and next step

P4-A free-text annotation marks many diagnosis/recommendation judgments uncertain pending manual review. E1 uses three tasks and E2 only S03; repeated calls are not independent task replications. Five E2 attempted actions failed execution and are retained as no-state-change outcomes. The 48-task P5 design expands difficulty, state coupling, and model families; it has not been executed.

After live collection, the offline P4-A coder was refined using manual review of seven wrong-verdict P3 records. This changed only the annotation labels and audit note; the 42 controlled stimuli, live prompts, model calls, and E1/E2 outcome files were unchanged. The final P4 baseline records the resulting analysis source.
