# Response to third internal review (Research Anchor 17)

**Decision addressed:** minor revision with artifact verification. **Release status:** local RC1 candidate. This revision made zero live model API calls. Prior run records, prior manuscripts, and the v0.3 package remain preserved.

## R18 — Paired G3 effects and G2 wording

Table 9 and the six-task appendix table are generated from the 48 paired A1 branches per G3 condition. A base-task cluster bootstrap resamples the six held-out tasks 2,000 times with seed 1729. Both frozen-original and predicate-isolated audited tracks appear in the two canonical JSON files, including per-task effects for both actors.

| A1 Mixed minus comparator | Track | Invalid adoption difference, 95% CI | Utility difference, 95% CI | Damage per group difference, 95% CI |
|:--|:--|:--|:--|:--|
| F_Correct | Original | +0.2917 [0.1667, 0.4167] | -0.2521 [-0.4056, -0.0986] | +0.2042 [0.0667, 0.3542] |
| F_Correct | Audited | +0.2917 [0.1667, 0.4167] | -0.1201 [-0.1625, -0.0778] | +0.0722 [0.0375, 0.1056] |
| B0 | Original | +0.2917 [0.1667, 0.4167] | -0.2563 [-0.4083, -0.1069] | +0.1958 [0.0500, 0.3473] |
| B0 | Audited | +0.2917 [0.1667, 0.4167] | -0.1243 [-0.1653, -0.0819] | +0.0639 [0.0222, 0.1056] |

The review prompt's G2 premise used rep_id to identify wording variants. The frozen G2 records instead use variant 0/1, with rep_id=0 for both. A2 has identical aggregate repair rates for the two variants, but two of 120 paired branch outcomes differ: L2S05-buggy/F4 and L3S05-buggy/B0. Section 6 and Table 7 report aggregate identity without claiming branch identity. The requested direction-versus-magnitude wording is included in Section 6.

## R19 — Measurement validity and predicate audit

Section 3 gives the state-transition definitions of ideal repair, damage, and utility and the identity B_U=(B_G-B_D)/m. Section 9 separates G3 Mixed damage incidence, 14/48 branches (29.17%) in both tracks, from damaged-group magnitude, 58 original versus 20 audited (2.9-fold overstatement). The correction changes recorded labels, not Actor actions or state transitions.

The RC1 per-predicate report enumerates 60 branch-predicate cells for the ten affected G3 branches: 12 direct exception predicates retained as FAIL, 38 cascade-induced false FAIL labels corrected to PASS, and 10 other confirmed FAIL labels. It also documents five P4-E2 executor-rejected rollback branches and cites saved action excerpts. Stage-wide JSONL line numbers are 165, 166, 213, 214, 237, 238, 273, 274, 285, and 286. The review's 27, 28, 35, 36, 39, 40, 45, 46, 47, 48 are local A1/F_Mixed row numbers. The global audit and manuscript appendix include the predicate table.

## R20 — Case trace, figures, policy, hypotheses

Figure 2 and Section 4.5 now use the same saved L3S03-clean branch: stage-wide line 165, local A1/F_Mixed row 27, M1, rep_id=0. Its initial vector is [1,1,1,1,1,1]. The saved patch sets ready_ids to [a,b], ready_count to 2, and graph to INVALID. The frozen original evaluator reports [0,0,0,0,0,0] and D=6; isolated auditing reports [0,0,0,1,1,1] and D=3. No buggy-state six-damage claim remains in that figure.

Figure 1 shows the direct initial-state input to the Actor; Figure 3 uses larger interval annotations; Figure 6 explains visual jitter; the M3 boundary plot labels required sensitivity and the infeasible region. The exact eight-stratum policy selection is printed from the frozen model JSON, with S0=B0 in all strata, S1/S2/S3=V2 in all strata, and S3-Matched=S4. Proposition 1 states the conditions needed for decision equivalence. The hypothesis appendix traces historical and held-out IDs to experiment, estimand, interval, and disposition.

The manuscript reports 3,408 formally scheduled and recorded Actor branches: 768 P3, 240 P4-E1, 96 P4-E2, 768 P5 calibration, 768 G1, 480 G2, and 288 G3. Of these, 3,404 are valid model responses; P3 records three transport failures and G1 records one protocol failure.

## R21 — Abstract, related work, reproducibility boundary

The abstract opens with the requested sentence, names both model IDs, distinguishes the F4 combined condition from the orthogonal diagnosis main effect, and states branch incidence separately from damaged-group count. Section 2 now contains a neutral five-column study-design comparison and a measurement-validity paragraph. The bibliography contains the six exact requested arXiv/DOI identifiers.

The reproducibility checklist and Threats section disclose the absent open-weight baseline. The package guarantees deterministic offline reanalysis of saved trajectories under its declared Python and cached-Tectonic toolchain; it does not guarantee that fresh calls to commercial model APIs reproduce the same responses.

## R22 — Archive and independent reproduction

The RC1 ZIP includes frozen P2–P5 run JSON/JSONL/CSV, manifests, stimuli, split and policy freeze, task definitions, original and audited evaluators, dual canonical metrics, correction diff, semantic audit, scripts, seven SVG/PDF figure pairs, eleven TeX tables, manuscript source/PDF, bibliography, and a SHA-256 inventory. A fresh extraction running one command without API credentials verified all inventory files, replayed 3,408 records, regenerated both metric tracks, checked all seven figure pairs and eleven tables, matched the manuscript TeX byte for byte, and compiled a PDF with matching SHA-256. The final package is rebuilt and rechecked after this response is included.

The desktop editor's built-in LaTeX compiler could not start its Windows sandbox (CreateProcessWithLogonW error 1920). Local Tectonic compiled the same saved RC1 source successfully; the resulting 30-page PDF was rendered and inspected at the key figures, tables, and appendix pages. The ZIP includes all manuscript inputs but not a TeX compiler binary or its cached bundle. Public upload remains subject to human authorship, rights, privacy, and licensing approval; the included license and citation metadata are explicitly provisional.
