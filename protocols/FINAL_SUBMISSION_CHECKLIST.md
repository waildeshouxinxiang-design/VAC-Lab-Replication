> **Historical Archive Note:** This document records an intermediate pre-release checkpoint and is superseded by the final publication metadata in the root README.md, CITATION.cff, and ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE.pdf.

# v1.0 submission-candidate artifact gate (historical)

Current status: the replication repository is public at https://github.com/waildeshouxinxiang-design/VAC-Lab-Replication. Human-confirmed author metadata and licensing terms now appear in the root README.md, LICENSE, and current manuscript. The checkpoints below describe the earlier local candidate; the present release must be checked against its own rebuilt artifacts.

## Archived checkpoint

The following nine checks are based on the fresh dual-archive extraction tests, 50 passing local tests, SHA-256 comparisons, compilation, and rendered PDF inspection. They certify a **local submission candidate**, not an actual journal upload or public-release authorization.

| Gate | Observed result | Status |
|:--|:--|:--|
| 1. Frozen baseline | v0.4-RC1 TeX/PDF hashes remain CD8EB715…3F678F and FC2A08C2…D1AE0C; prior raw P2–P5 records and canonical metric values remain unchanged | PASS |
| 2. Reviewer edits | F01–F08 and G01–G05 are mapped to evidence in CROSS_REVIEWER_RECONCILIATION; the five-part abstract has 236 words and the conclusion uses the authorized opening | PASS |
| 3. Phase and reference accounting | Seven-phase table recomputes 3,408 scheduled and 3,404 valid model responses; 32 bibliography keys resolve, with no abbreviated “and others” author field | PASS |
| 4. Outcome audit | Dual canonical tracks and correction diff regenerate byte for byte; ten G3 branches yield 12 direct exceptions, 38 corrected cascade labels, and ten other FAIL predicates | PASS |
| 5. Visual and table assets | Seven RC1 figure pairs/eleven RC1 tables and seven v1.0 figure pairs/three submission-only tables regenerate exactly; Figure 3 labels, M3 endpoint, and exception reasons pass focused checks | PASS |
| 6. Manuscript build | Both manuscript PDFs compile under cached Tectonic with exact packaged SHA-256; v1.0 has 33 pages, 99 four-decimal literals and nine primary numeric/structural checks pass, and key pages render without observed clipping | PASS |
| 7. Replication archive | VAC-Lab-Replication-RC1.zip CRC and SHA inventory pass in a fresh extraction; one offline command replays 3,408 recorded branches and verifies both manuscript versions | PASS |
| 8. Flat submission archive | EMSE_SUBMISSION_SOURCE.zip has 27 root-only entries, including all 17 referenced table files, seven figure PDFs, bibliography and BBL; its clean extraction compiles to a byte-identical PDF | PASS |
| 9. Test and API boundary | Full local unit suite: 50/50 passing; both clean-room runs use no model credentials and report zero model API calls | PASS |

Replication command after extracting the RC1 archive:

    python reproduce_offline.py

The flat archive is intended for the journal's source-upload workflow; its main TeX file is ACR_R2_MANUSCRIPT_v1.0-SUBMISSION-CANDIDATE.tex. Both clean builds require an installed Python/Tectonic toolchain with cached TeX resources. The package contains every article source and data input, but no compiler binary or cache.

[Springer Nature's LaTeX author support](https://www.springernature.com/gp/authors/campaigns/latex-author-support) states that submitted source files should be in one directory; the flat archive meets this packaging rule.

**Human release gate remains open:** confirm author names, affiliations, corresponding author, originality and prior-submission declarations, rights for model outputs and third-party materials, privacy, funding/conflicts/ethics statements, license, and repository DOI or archival destination. No file has been uploaded or submitted.

## Archived v0.4-RC1 gate

This is the nine-part artifact gate for the local v0.4-RC1 candidate. Evidence is the final fresh-extraction run of reproduce_offline.py, its machine-readable audit/reproduction_rc1.json, the inventory, unit tests, and visual PDF inspection. The checks establish offline reproducibility of recorded evidence; public release is a separate human decision.

| Gate | Required observation | Status |
|:--|:--|:--|
| 1. Archive completeness | ZIP contains P2–P5 raw records and manifests, frozen task/stimulus/policy files, both evaluators, scripts, canonical metrics, manuscript inputs, and README | PASS |
| 2. Archive integrity | ZIP CRC passes; every inventory-listed file in a fresh extraction matches its SHA-256 | PASS |
| 3. Formal accounting | Offline replay reads 3,408 recorded branches with phase counts 768/240/96/768/768/480/288, retaining four recorded failures | PASS |
| 4. Dual-track audit | Both canonical JSON files and correction diff regenerate byte for byte; ten G3 branches change, with 60 predicate cells classified 12 direct exceptions, 38 corrected cascade labels, 10 other FAIL | PASS |
| 5. Paired estimates | Six G3 task effects and 2,000 seeded cluster-bootstrap draws regenerate in both tracks for both actors | PASS |
| 6. Display assets | Seven SVG/PDF figure pairs and eleven TeX tables regenerate byte for byte; integrity checks cover the Figure 2 trace and other revised labels | PASS |
| 7. Manuscript source and numbers | RC1 TeX regenerates byte for byte; 99 four-decimal literals and nine primary structural claims pass the numeric gate; required bibliography resolves | PASS |
| 8. PDF and layout | Cached Tectonic rebuilds a PDF with the packaged PDF's exact SHA-256; 30-page layout and key pages were rendered and visually inspected | PASS |
| 9. Offline/no-credential execution | Clean extraction runs one command with both API key variables absent and reports zero model API calls; full local test suite passes | PASS |

## Reproduction command

From a fresh extraction of VAC-Lab-Replication-RC1.zip, enter the VAC-Lab-Replication-RC1 directory and run:

    python reproduce_offline.py

The tested environment used Python 3.11 or later and Tectonic with a locally cached TeX bundle. The runner sets a fixed source-date epoch for byte-exact PDF generation and calls Tectonic with only-cached mode. It does not invoke model adapters. Machine-readable results are written to audit/reproduction_rc1.json. The archive supplies all data, code, TeX source, figures, tables, and bibliography, but does not bundle Python, Tectonic, or the TeX cache.

## Release decision outside the artifact gate

**Not approved for public upload by this checklist.** The human research owner must confirm authorship, distribution rights for recorded model outputs and dependencies, privacy, and final license/citation metadata. The lack of an open-weight model and independent human labels remains disclosed in the manuscript and reproducibility checklist. Live API reruns are a different experiment and can drift.
