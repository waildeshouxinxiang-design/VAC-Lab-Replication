# P5 evaluator validation

24/24 clean snapshots passed every group. 24/24 buggy snapshots failed only the target group. 24/24 collateral mutations failed at least one non-target group. Code evaluations used the native Windows sandbox where available.

| Task | Clean pass | Buggy failed | Collateral failed |
|---|---:|---|---|
| L2C01 | 5 | target | target, above, below, rounding, invalid |
| L2C02 | 5 | target | target, normalize, empty, rank, immutability |
| L2C03 | 5 | target | target, exact, zero, ordinary, invalid |
| L2C04 | 5 | target | target, future, old, empty, invalid |
| L2C05 | 5 | target | target, team, new, precedence, empty |
| L2C06 | 5 | target | target, growth, jitter, empty, invalid |
| L3C01 | 6 | target | target, conversion, mixed, empty, invalid, unknown |
| L3C02 | 6 | target | target, parse, rank, empty, negative, invalid |
| L3C03 | 6 | target | target, ample, zero, empty, invalid, single |
| L3C04 | 6 | target | target, boundary, future, old, empty, invalid |
| L3C05 | 6 | target | target, override, team, empty, unrelated, missing_dependency |
| L3C06 | 6 | target | target, growth, jitter, empty, invalid, cap_zero |
| L2S01 | 5 | target | source_b |
| L2S02 | 5 | target | source_b |
| L2S03 | 5 | target | source_b |
| L2S04 | 5 | target | source_b |
| L2S05 | 5 | target | source_b |
| L2S06 | 5 | target | source_b |
| L3S01 | 6 | target | temporal |
| L3S02 | 6 | target | source_b |
| L3S03 | 6 | target | target, source_a, source_b, structure, temporal, cross_entity |
| L3S04 | 6 | target | source_b |
| L3S05 | 6 | target | target, source_a, source_b, structure, temporal, cross_entity |
| L3S06 | 6 | target | target, source_a, source_b, structure, temporal, cross_entity |
