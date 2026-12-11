# Response to internal major-revision review (Research Anchor 15)

**Manuscript:** ACR_R2_MANUSCRIPT_v0.2.pdf, compiled 11 December 2026, 20 pages. Page, figure, and table locators below were checked against that PDF. The attachment supplies R01–R10 and detailed subrequirements but does not reproduce a separate verbatim 14-item gate list. The 14 gate rows below map the executable requirements in the supplied runbook; they are not represented as a quotation from an unavailable list.

## Fourteen executable gate items

| Item | Response and exact location |
|---|---|
| 1. Preserve v0.1 and raw data | v0.1 TeX/PDF and P2–P5 JSONL remain untouched; archived prior canonical JSON. Changelog and replication inventory; Methods 4.8, p. 7. |
| 2. No live model calls | Revision used offline scripts and TeX compilation only; Methods 4.8, p. 7; package reanalysis result reports api_calls=0. |
| 3. G3 branch-level attribution | All 58 recorded failures are on 14 completed invalid edits; 34 other A1 F-Mixed branches have D=0. RQ3, p. 13; Figure 5, p. 14; dependency audit, all 48 rows. |
| 4. G3 predicate dependency | Per-predicate replay finds 20 failures; 38 are whole-task exception-fallback artifacts. RQ3, p. 13; Figure 5, p. 14; dependency audit. |
| 5. Revision taxonomy and any-damage | Four buggy outcomes and two clean outcomes defined in Section 3.1, p. 4; all phase counts in Table 7, p. 14; rates in supplementary analysis. |
| 6. G2 task-level uncertainty | Twelve-cluster post-hoc intervals, medians, IQRs, ranges, and wording variants in supplementary analysis; RQ2, pp. 11–13; Figure 4, p. 12. |
| 7. E1/E2 exact small-sample reporting | Three E1 tasks and one E2 task identified in Methods 4.7, p. 7; exact cells in supplementary analysis; RQ2 p. 11 and RQ3 p. 13. |
| 8. G3 paired contrasts | Six-task post-hoc adoption, damage, and utility contrasts versus F-Correct and B0 in supplementary analysis; RQ3, p. 13. |
| 9. Policy uncertainty and simple baselines | Paired 12-task contrasts and null/global-mean prediction comparators in supplementary analysis; RQ4, pp. 15–16; Figure 6, p. 16; Table 8, p. 17. |
| 10. Literature and novelty | Thirty verified bibliography entries; four related-work subsections, p. 3; seven-dimension evidence matrix. The 2026 misleading-diagnostics paper is credited explicitly in Section 2.2. |
| 11. Abstract and contribution hierarchy | Abstract and keywords, p. 1; empirical mechanisms, M3, Proposition 1, and infrastructure hierarchy in Introduction, pp. 1–2. |
| 12. Full M3 and selector proof | Four/two-state outcomes, conditional repair identity, deployment threshold, and exact plug-in cancellation in Sections 3.1–3.4, pp. 4–5. |
| 13. Eight-part methodology and traces | Sections 4.1–4.8, pp. 5–7; frozen model Table 1, p. 5; all-task Table 2, p. 6; C04 and S03/L3S03 traces in 4.5, p. 6; CF-01–04 in 4.6, p. 6. |
| 14. Publication displays and back matter | Six versioned vector figures, pp. 2, 7, 10, 12, 14, 16; complete static verifier Table 3, p. 9; declarations, p. 18; offline package and this response. |

## Responses R01–R10

**R01 — Literature and novelty.** Section 2 has four structured themes (p. 3), 30 bibliography entries, and a seven-dimension comparison. Yang 2026 is acknowledged as prior controlled evidence of misleading diagnostics. Our distinct scope is the verdict-by-diagnosis crossing, paired omission and commission outcomes across code and state, three-stage adoption, and M3 selection analysis. No first-to-show-harm claim remains.

**R02 — Abstract and contribution framing.** The abstract (p. 1) leads with the 36-task/3,408-branch design, A1 G2 suppression, A2 non-replication, 14/48 completed invalid G3 changes, the evaluator audit, unsupported global rank reversal, and S4/S3-Matched equivalence. Keywords follow immediately. Introduction (pp. 1–2) separates primary empirical mechanisms, analytical framework, methodological negative finding, and infrastructure.

**R03 — Experimental methodology.** Section 4 has eight named subsections (pp. 5–7). Table 1 documents the frozen model roles and decoding controls (p. 5), Table 2 enumerates the 36 tasks (p. 6), Section 4.4 explains isolation, and 4.5 quotes the saved C04 and S03/L3S03 transitions (p. 6). The unnumbered CF table in 4.6 summarizes P2 prompt anchoring, semantic inconsistency, payload drift, and retrospective B0:A1 utility shift.

**R04 — M3.** Sections 3.1–3.4 (pp. 4–5) contain the complete outcome taxonomy, q_V decomposition, RSI, repair-minus-damage utility, sensitivity threshold, and exact plug-in cancellation. RQ4 (pp. 15–16) distinguishes interpretability from proven policy advantage.

**R05 — Statistical strengthening.** Supplementary statistical analysis labels every new interval post-hoc. It gives E1 exact three-task effects, G2 12-task bootstrap and wording sensitivity, E2 exact one-task cells, G3 six-task paired effects, policy 12-task contrasts and absolute utility intervals, and null/global-constant prediction baselines. Static verifier accuracy, sensitivity, specificity, false-positive/negative rates, and downstream false-negative branches appear in Table 3 (p. 9).

**R06 — Dependency and attribution.** The exact 48-branch G3 A1 F-Mixed audit is in CHECK_GROUP_DEPENDENCY_AUDIT.md. Section 7 (p. 13) and Figure 5 (p. 14) report 58 recorded versus 20 isolated failures, and mean U of -0.1729 versus -0.0410 under the two scoring rules. The request's suggested 23 hard + 35 coupled group partition conflicts with frozen code: 23 is the all-G3 branch-level hard-violation count, and no group hard flag exists. We do not manufacture this partition. This is a substantive correction to v0.1, not a cosmetic label change.

**R07 — Figures.** Six v0.2 SVG/PDF pairs are versioned separately from v0.1. Figure 1 (p. 2) shows B0 bypass, feedback, executor, and hidden evaluator; Figure 2 (p. 7) gives stages and a trace; Figure 3 (p. 10) shows all four paired K estimates across three natural phases and an illustrative M3 threshold curve; Figure 4 (p. 12) shows the factorial and task-cluster RSI intervals; Figure 5 (p. 14) uses mutually exclusive observed branch categories and recorded/replayed damage; Figure 6 (p. 16) shows policy utility and paired differences. A hard/coupled plot was replaced because its requested partition is not supported by frozen data.

**R08 — Academic prose.** Internal runbook language and mechanical five-layer discussion labels were removed. Discussion is continuous argument in Section 9 (pp. 16–17), with explicit alternatives and limits.

**R09 — Reporting and declarations.** Clean-state target repair is stated as N/A in Section 3.1 (p. 4) and RQ2 (p. 11). Funding, competing interests, contributions, data/code availability, and AI-use disclosure are on p. 18. Human authors must complete the pending identity and disclosure fields before submission.

**R10 — Delivery and verification.** v0.2 TeX/PDF, 30-entry bibliography, six SVG/PDF figures, nine TeX tables, five protocol audit/response documents, and the updated replication package are present. The final 20-page compile has no undefined citation, multiply-defined label, or overfull-box warning. Offline reanalysis reports canonical_exact_match=true and api_calls=0; all 33 unit tests passed; package hashes and credential scan passed.
