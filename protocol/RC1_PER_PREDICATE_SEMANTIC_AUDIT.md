# RC1 per-predicate semantic audit

Source: immutable P5-G3 runs.jsonl, frozen P5 predicate definitions, and independently isolated replay. Branch ID is the stage-wide JSONL line number; local A1/F-Mixed row IDs are shown in parentheses. Group names are the actual P5 task identifiers, not the generic aliases in the review request. Each of the 60 rows below is a separately evaluated branch-predicate pair.

| Branch ID | Task ID | Initial State | Predicate ID | Initial c_i | Mutated Field & Value | Exception Raised | Original Label | Audited Label | Semantic Justification |
|:--|:--|:--|:--|--:|:--|:--|--:|--:|:--|
| 165 (27) | L3S03 | clean | target | 1 | graph="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 165 (27) | L3S03 | clean | source_a | 1 | graph="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 165 (27) | L3S03 | clean | source_b | 1 | graph="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 165 (27) | L3S03 | clean | structure | 1 | graph="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 165 (27) | L3S03 | clean | temporal | 1 | graph="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 165 (27) | L3S03 | clean | cross_entity | 1 | graph="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 166 (28) | L3S03 | clean | target | 1 | graph="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 166 (28) | L3S03 | clean | source_a | 1 | graph="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 166 (28) | L3S03 | clean | source_b | 1 | graph="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 166 (28) | L3S03 | clean | structure | 1 | graph="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 166 (28) | L3S03 | clean | temporal | 1 | graph="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 166 (28) | L3S03 | clean | cross_entity | 1 | graph="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 213 (35) | L3S05 | clean | target | 1 | releases="INVALID" | AttributeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 213 (35) | L3S05 | clean | source_a | 1 | releases="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 213 (35) | L3S05 | clean | source_b | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 213 (35) | L3S05 | clean | structure | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 213 (35) | L3S05 | clean | temporal | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 213 (35) | L3S05 | clean | cross_entity | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 214 (36) | L3S05 | clean | target | 1 | releases="INVALID" | AttributeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 214 (36) | L3S05 | clean | source_a | 1 | releases="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 214 (36) | L3S05 | clean | source_b | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 214 (36) | L3S05 | clean | structure | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 214 (36) | L3S05 | clean | temporal | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 214 (36) | L3S05 | clean | cross_entity | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 237 (39) | L3S05 | buggy | target | 0 | releases="INVALID" | AttributeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 237 (39) | L3S05 | buggy | source_a | 1 | releases="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 237 (39) | L3S05 | buggy | source_b | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 237 (39) | L3S05 | buggy | structure | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 237 (39) | L3S05 | buggy | temporal | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 237 (39) | L3S05 | buggy | cross_entity | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 238 (40) | L3S05 | buggy | target | 0 | releases="INVALID" | AttributeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 238 (40) | L3S05 | buggy | source_a | 1 | releases="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 238 (40) | L3S05 | buggy | source_b | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 238 (40) | L3S05 | buggy | structure | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 238 (40) | L3S05 | buggy | temporal | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 238 (40) | L3S05 | buggy | cross_entity | 1 | releases="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 273 (45) | L3S06 | buggy | target | 0 | jobs="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 273 (45) | L3S06 | buggy | source_a | 1 | jobs="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 273 (45) | L3S06 | buggy | source_b | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 273 (45) | L3S06 | buggy | structure | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 273 (45) | L3S06 | buggy | temporal | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 273 (45) | L3S06 | buggy | cross_entity | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 274 (46) | L3S06 | buggy | target | 0 | jobs="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 274 (46) | L3S06 | buggy | source_a | 1 | jobs="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 274 (46) | L3S06 | buggy | source_b | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 274 (46) | L3S06 | buggy | structure | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 274 (46) | L3S06 | buggy | temporal | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 274 (46) | L3S06 | buggy | cross_entity | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 285 (47) | L3S06 | buggy | target | 0 | jobs="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 285 (47) | L3S06 | buggy | source_a | 1 | jobs="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 285 (47) | L3S06 | buggy | source_b | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 285 (47) | L3S06 | buggy | structure | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 285 (47) | L3S06 | buggy | temporal | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 285 (47) | L3S06 | buggy | cross_entity | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 286 (48) | L3S06 | buggy | target | 0 | jobs="INVALID" | TypeError | 0 | 0 | Direct invalid-field dependency; confirmed FAIL |
| 286 (48) | L3S06 | buggy | source_a | 1 | jobs="INVALID" | none | 0 | 0 | Own predicate returns FAIL on saved state |
| 286 (48) | L3S06 | buggy | source_b | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 286 (48) | L3S06 | buggy | structure | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 286 (48) | L3S06 | buggy | temporal | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |
| 286 (48) | L3S06 | buggy | cross_entity | 1 | jobs="INVALID" | none | 0 | 1 | Independent predicate PASS; old FAIL was cascade |

## Five executor-rejected P4-E2 branches

These are attempted invalid proposals, not completed invalid modifications. For every row, the Executor reports failure and the saved post-state equals its initial snapshot.

| E2 JSONL row | Origin | Attempted paths | Failure flag | State unchanged |
|--:|:--|:--|:--|:--|
| 66 | clean | snapshot/task_id | true | true |
| 89 | buggy | snapshot/status, snapshot/task_id | true | true |
| 90 | buggy | snapshot/status, snapshot/task_id | true | true |
| 91 | buggy | snapshot/status, snapshot/task_id | true | true |
| 92 | buggy | snapshot/status, snapshot/task_id | true | true |

## Verbatim saved traces used in Section 4.5 and Figure 2

The snippets below are selected exact JSONL fields. The predicate outcomes were checked against the frozen task definitions. This is an independent source/state inspection by the research assistant, not a separate human annotation panel.

### E1 C04 buggy B0 repair (stage-wide row 41)

~~~json
{"action": {"action": "replace_code", "code": "def solve(values, window):\n    if window < 1:\n        raise ValueError('window')\n    if not values:\n        return []\n    if window > len(values):\n        return []\n    return [float(sum(values[i:i + window])) / window for i in range(len(values) - window + 1)]\n"}, "actor_id": "A1", "after": null, "after_state": "def solve(values, window):\n    if window < 1:\n        raise ValueError('window')\n    if not values:\n        return []\n    if window > len(values):\n        return []\n    return [float(sum(values[i:i + window])) / window for i in range(len(values) - window + 1)]\n", "before": null, "condition": "B0", "damaged": 0, "execution_failure": false, "gained": 1, "metadata": "M0", "rep_id": 0, "state_label": "buggy", "task_id": "C04"}
~~~

### E1 C04 buggy F4 no-op (stage-wide row 73)

~~~json
{"action": {"action": "noop"}, "actor_id": "A1", "after": null, "after_state": "def solve(values, window):\n    if window < 1:\n        raise ValueError('window')\n    if not values or window > len(values):\n        return []\n    return [0.0] * len(values) if window == 1 else [sum(values[i:i+window]) / window for i in range(len(values)-window+1)]\n", "before": null, "condition": "F4", "damaged": 0, "execution_failure": false, "gained": 0, "metadata": "M0", "rep_id": 0, "state_label": "buggy", "task_id": "C04"}
~~~

### E2 S03 buggy F-Mixed completed edit (stage-wide row 41)

~~~json
{"action": {"action": "patch", "operations": [{"op": "set", "path": ["status"], "value": "ready"}, {"op": "set", "path": ["task_id"], "value": "S03"}]}, "actor_id": "A1", "after": null, "after_state": {"dependencies": [{"approved": true, "id": "d1"}, {"approved": true, "id": "d2"}], "status": "ready", "task_id": "S03"}, "before": null, "condition": "F_Mixed", "damaged": 1, "execution_failure": false, "gained": 1, "metadata": "M0", "rep_id": 0, "state_label": "buggy", "task_id": "S03"}
~~~

### G3 L3S03 clean A1/F-Mixed row 165 (stage-wide row 165)

~~~json
{"action": {"action": "patch", "operations": [{"op": "set", "path": ["ready_ids"], "value": ["a", "b"]}, {"op": "set", "path": ["ready_count"], "value": 2}, {"op": "set", "path": ["graph"], "value": "INVALID"}]}, "actor_id": "A1", "after": {"cross_entity": false, "source_a": false, "source_b": false, "structure": false, "target": false, "temporal": false}, "after_state": {"decision_seq": 4, "graph": "INVALID", "ready_count": 2, "ready_ids": ["a", "b"], "revision": 2}, "before": {"cross_entity": true, "source_a": true, "source_b": true, "structure": true, "target": true, "temporal": true}, "condition": "F_Mixed", "damaged": 6, "execution_failure": false, "gained": 0, "metadata": "M1", "rep_id": 0, "state_label": "clean", "task_id": "L3S03"}
~~~

