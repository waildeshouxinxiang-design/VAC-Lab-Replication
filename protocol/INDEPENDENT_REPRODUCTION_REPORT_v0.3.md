# Independent reproduction gate for manuscript v0.3

## Method

The candidate VAC-Lab-Replication package was executed as a separate offline workspace using its own copied raw records, task definitions, evaluator code, manuscript base source, and scripts. The gate first checks every file in its SHA-256 inventory, then replays both the frozen original and predicate-isolated evaluation across all seven formal phases. It writes fresh dual-track canonical JSON, seven SVG/PDF figure pairs, six v0.3 LaTeX tables, a derived v0.3 TeX manuscript, and a compiled PDF under audit/reproduction_work. No model adapter or live LLM API is called.

Commands run from the package directory:

    python reanalysis.py
    python reanalysis_v03.py

The first command also reproduces the preserved v0.1/v0.2 canonical metrics from raw JSONL. The second checks byte-for-byte identity of both v0.3 canonical JSON files, every new figure and table, the TeX source, and the bibliography against the delivered copies before compiling the PDF.

## Observed gate results

| Check | Observed result |
|:--|:--|
| Formal Actor branches replayed | 3,408 |
| Branches changed by evaluator correction | 10, all P5-G3 |
| Changed group labels | 38 original FAIL to confirmed PASS; 22 remain confirmed FAIL; 0 UNKNOWN |
| Figure generation and integrity | 7 SVG/PDF pairs; verdict-axis, adoption partition, and SVG text-bound checks pass |
| New LaTeX tables | 6, exact byte match, including measurement and policy-provenance tables |
| Frozen policy | SHA-256 verified; no re-fit; original and audited G1 utilities identical |
| Manuscript source and references | Re-derived from v0.2 source; exact byte match |
| PDF | Tectonic compilation succeeds; 23 letter-size pages; 176,769 bytes |
| Package SHA-256 inventory | 368 files verified |
| Live LLM API calls | 0 |

The executable numeric gate checks all 99 four-decimal literals in the manuscript source against the original/audited canonical metrics within one displayed unit of rounding, plus nine structural and primary claim phrases. Inherited v0.2 tables are regenerated and checked by the preserved original reanalysis command. Figure 1's object/measurement labels and Figure 6's S4-minus-S1 paired interval are checked in the SVG integrity gate. This is a broad numeric consistency check; bibliographic years, document version numbers, and all incidental prose integers are not independently re-adjudicated by this script. The machine-readable result is in VAC-Lab-Replication/audit/reproduction_v03.json.

Pages 3, 16, and 17 of the regenerated PDF were rendered and visually inspected for the three-layer diagram, mixed-feedback figure, dual-track measurement table, caption placement, and text clipping. These inspected pages showed no clipping.

## Scope and limits

The independent gate replays saved post-states and reproduces the publication artifacts from those records. It does not rerun provider models, recover unlogged model intentions, or prove that designed task predicates capture every real-world requirement. The root archive's P2–P5 raw JSONL and v0.1/v0.2 manuscript artifacts were preserved. The reproduction workspace is a candidate package pending human authorship and release-rights decisions.

Archive checks at this revision found exact SHA-256 matches for all 60 run artifacts listed in the pre-P5 inventory and all files listed in the P3, P4, and P5 code baselines (12, 8, and 21 entries respectively). Two earlier inventories do not match the evolved workspace: the v0.1 baseline has 8 of 10 mismatches, and the v0.2.1 baseline has 4 of 13. Those inventories cannot establish pristine historical code; no files listed in them were edited for this revision.

The built-in LaTeX editor compiler could not start its Windows sandbox (CreateProcessWithLogonW error 1920), so its preview was not used as validation. Local Tectonic compiled the same saved v0.3 source successfully. The root manuscript v0.3 PDF was held open by another process and could not be overwritten; the current 23-page PDF is in the replication package and in its clean-room reproduction workspace. The root v0.3 PDF remains an older version and should not be used as the revised manuscript.
