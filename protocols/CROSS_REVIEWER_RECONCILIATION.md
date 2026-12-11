# Anchor 18 / 18-A cross-reviewer reconciliation

This log reconciles GPT-6.2's F01–F08 and Gemini's G01–G05 under the authorized final-polish boundary. The v0.4-RC1 TeX and PDF remain byte-for-byte unchanged. The v1.0 submission candidate uses separate tables_v10 and figures_v10 assets so its corrections do not retroactively alter the RC1 reproduction inputs. No canonical metric values or raw P2–P5 trajectories were changed; no live model calls were made.

| Item | Adjudication and implementation | Evidence |
|:--|:--|:--|
| F01 | Replaced “completed” with scheduled and recorded accounting, explicitly separating 3,404 valid responses, three transport failures, and one protocol failure. | v1.0 Introduction and phase table |
| F02 | Changed the related-work lead to the requested neutral Table 1 reference. | v1.0 Section 2 |
| F03 | Added Barr et al. (2015), DOI 10.1109/TSE.2014.2372785, to the bibliography and cited it in Measurement validity. | references.bib; v1.0 Section 2.5 |
| F04 | Added a seven-phase table derived from frozen JSONL, with 3,408 scheduled and 3,404 valid responses. Executor-rejected proposals remain valid model responses but yield unchanged-state utility zero. | tables_v10/V10_Phases.tex; p6_submission_assets.py |
| F05 | Clarified that the branch-level outcome taxonomy is identical in both evaluator tracks because all ten changed branches retain at least one damaged group. | tables_v10/V2T8.tex |
| F06 | Changed the small-cell variance statement to a candidate explanation; the text now identifies three calibration tasks per cell. | v1.0 RQ4 |
| F07 | Labeled 12 direct exception predicates “direct invalid field (FAIL)” and ten independently failing source predicates “direct source violation (1->0)” in the v1.0 table. Expanded abbreviated bibliography author lists and checked all 32 entries for author, title, year, venue/preprint descriptor, and DOI/arXiv ID or official source URL. Preserved the specified Baltes 2027 year and 2026 online note. | tables_v10/V4_Exceptions.tex; references.bib |
| F08 | Enlarged Figure 3 interval annotations from 12 to 13 SVG points and extended the M3 curve to the s*=1 boundary at q0=0.86. | p6_figures_v10.py; figures_v10 |
| G01 | Inserted the authorized controlled micro-benchmark and external-validity paragraph verbatim after the task-prompt sentence. | v1.0 Section 4.3 |
| G02 | Introduced all eight scientific phase names at the start of Methodology, with P2 explicitly outside formal inference, and smoothed the held-out G2 opening. | v1.0 Sections 4 and 6 |
| G03 | Replaced the Conclusion opening with the exact authorized sentence and clarified the Introduction's measurement contribution as evaluator failure. Figure 1 and Discussion do not attribute score distortion to the verifier message itself. | v1.0 Introduction, Figure 1 caption, Discussion, Conclusion |
| G04 | Recast the abstract into Context, Objective, Method, Results, Conclusions. The 236-word abstract retains every specified structural count, model ID, primary estimate, failure count, and negative selector result. | v1.0 abstract; test_p6_submission.py |
| G05 | Built a dual-version replication ZIP and a separate flat-root LaTeX upload ZIP. Fresh extractions compile both manuscript versions and the flattened source without model credentials. | reproduce_offline.py; p6_flat_submission.py; independent reproduction report |

The source names requested in F07/F08 refer to the prior figure/table generation structure. The owned generation paths here are p6_figures_v04.py and the v04/v02 table files. The submission changes are versioned as p6_figures_v10.py and tables_v10; the old assets remain intact for exact RC1 replay.

The bibliographic audit used official arXiv, ACL Anthology, IEEE, and Springer records for the previously abbreviated or newly added entries. A URL is retained where a historical report or proceedings item has no known DOI or arXiv identifier. This is metadata completeness, not independent validation of every claim made by each cited study.
