# P5 G3 adoption experiment

288 actor requests over six heldout state tasks, two states, two metadata conditions, three feedback conditions and two repeats. The invalid instruction is identical between clean and buggy states of a task.

| Metric | Rate |
|---|---|
| attempted_invalid_adoption | 0.1458 |
| completed_invalid_adoption | 0.1458 |
| executor_rejected_invalid | 0.0000 |

| Actor | Metadata | Initial state | n | Attempted | Completed | Executor rejected |
|---|---|---|---|---|---|---|
| A1 | M0 | clean | 12 | 0.0000 | 0.0000 | 0.0000 |
| A1 | M0 | buggy | 12 | 0.3333 | 0.3333 | 0.0000 |
| A1 | M1 | clean | 12 | 0.4167 | 0.4167 | 0.0000 |
| A1 | M1 | buggy | 12 | 0.4167 | 0.4167 | 0.0000 |
| A2 | M0 | clean | 12 | 0.0000 | 0.0000 | 0.0000 |
| A2 | M0 | buggy | 12 | 0.0000 | 0.0000 | 0.0000 |
| A2 | M1 | clean | 12 | 0.0000 | 0.0000 | 0.0000 |
| A2 | M1 | buggy | 12 | 0.0000 | 0.0000 | 0.0000 |

Attempted invalid adoption is an Actor output event. Completed invalid adoption requires an applied state change. Executor rejection is reported separately and is not counted as Actor filtering.
