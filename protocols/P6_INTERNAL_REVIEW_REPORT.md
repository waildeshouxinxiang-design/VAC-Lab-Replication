# P6 internal reviewer audit

**Status:** candidate manuscript and archive pass the checks below; submission remains subject to human scientific, legal, and authorship review. No live LLM API calls were made in P6.

## Quantitative claim trace

The path is manuscript/table/figure → `P6_CANONICAL_METRICS.json` → `vaclab/p6_audit.py` → frozen JSONL. The canonical object was recomputed exactly from raw data during the package's one-command reanalysis. The high-impact numeric claims were checked as follows:

| Claim in main text | Canonical field | Audit result |
|---|---|
| Formal P3–P5 Actor branches 3,408 | `A01_accounting.formal_total_actor_branches` | Exact |
| P3 interaction −0.0104, G1 interaction −0.0073 | `natural.P3.I12`, `natural.P5_G1.I12` | Exact to manuscript rounding |
| Four held-out paired K estimates and cluster intervals | `natural.P5_G1.K` | Table T3 generated directly |
| P4 A2 interaction −0.6667; G2 A2 interaction 0 | `P4.E1.A2.tau_VD`, `A02_G2.effects.A2.tau_VD` | Exact to manuscript rounding |
| G2 clean/buggy 24 per Actor × Condition cell | `A02_G2.cells` | All 20 cells have n=24 |
| A1 F-Mixed 14 invalid completion branches and 58 damaged groups | `A03_A06_G3.A1_mixed` and `cells_24` | Exact; 30 hard groups, 24 coupled source groups, 4 target groups |
| 23 hard-violation branch flags across all G3 | sum over `A03_A06_G3.cells_24` | Exact; distinct unit from hard-group count |
| S4 = S3-Matched = 0.0691 versus pooled 0.0872 | `A04_A05_policy.frozen_policy_evaluation.policies` | Exact to manuscript rounding |
| Four-stratum sensitivity 0.0767 versus frozen eight-stratum 0.0691 | `A04_A05_policy.four_strata`, `eight_strata` | Exact; sensitivity marked post-hoc |
| M3 MAE/RMSE 0.0171/0.0213 and null/constant comparators | `A04_A05_policy.prediction_error` | Exact to manuscript rounding |

All six citation keys in the manuscript resolve in `references.bib`. Bibliographic metadata were compared to original proceedings/publisher/author records as listed in `RELATED_WORK_EVIDENCE_MATRIX.md`. “Gu et al.” lacked an identifiable paper in the supplied materials and is not cited. The prohibited novelty claim is absent. The A2 non-replication, absent global rank reversal, and S4 negative result appear in the abstract and main text.

## Artifact, security, and layout audit

- `vaclab/p6_review.py` reports 17/17 automated checks true: exact raw-to-canonical match, 11 sections, 9,526 counted words, six SVG/PDF figure pairs, eight CSV/LaTeX table pairs, complete citation keys, exact package hashes, and no credential-pattern matches among 244 scanned package files.
- `tectonic` compiled the TeX source successfully with BibTeX. The resulting PDF has 23 pages at US Letter size. Pages 1, 6, 13–17, and 22–23 were rendered with Poppler and visually inspected for title/abstract, proof, figures, table legibility, and references. Tables T5 and T6 occupy dedicated float pages but are fully visible and readable.
- The package's `python reanalysis.py` returned `{"api_calls":0,"canonical_exact_match":true,"figures":6,"tables":8}`. This validates offline computation, not repeatability of live model outputs.
- The source `protocol/REPLICATION_SHA256.json` and package `audit/SHA256.json` identify copied files. Existing P2–P5 raw records were read and copied; no existing run artifact was overwritten by the P6 analysis.

## Remaining review boundaries

The automated audit checks selected high-impact manuscript claims and all generated display inputs. It does not independently certify the scientific adequacy of every task requirement or every interpretation sentence. No independent human label set or third/open-weight model family was added. The package is local with provisional license and citation metadata. Those are submission gates for the human owner, not completed P6 experiments.
