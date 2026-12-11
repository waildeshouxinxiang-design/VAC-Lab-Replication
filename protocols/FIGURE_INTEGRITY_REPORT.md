# Figure integrity report

Seven v0.3 SVG/PDF figure pairs were generated from frozen metrics. Automated XML checks passed:

- Figure 4 G2/A1 F1 and F2 are on the Fail verdict x-coordinate with repair rates 1.000 and 0.250; F3 and F4 are on Pass with rates 1.000 and 0.125.
- Figure 5 P4-E2/A1 shows 11 completed, 5 attempted but rejected, and 0 without an invalid proposal.
- Figure 1 shows X0, optional verifier message or B0 bypass, Actor, Executor, X1, ideal task vector and measured evaluator vector as distinct layers.
- Figure 6 prints paired S4-minus-S1 95% interval alongside the point contrast; original and audited policy utilities coincide because G1 had no corrected branches.
- All 239 SVG text elements have estimated text bounds within their viewBoxes (using a conservative Arial/Helvetica character-width estimate); XML anchor coordinates were also checked.

The executable integrity check is vaclab/p6_figure_integrity.py. It validates SVG data mappings and geometric text bounds; it is not a substitute for visual PDF inspection.
