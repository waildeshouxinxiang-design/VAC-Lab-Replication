# Policy freeze provenance

The Design Authority's Anchor 13 sketch used four strata h'=(Actor,Level). The implemented pre-unblinding amendment used eight strata h=(Actor,Kind,Level); the frozen model file explicitly stores features [actor,kind,level] and eight mappings for each strategy. The following UTC filesystem metadata and SHA-256 values corroborate sequence but do not constitute a signed or Git-backed historical proof.

| File | Creation UTC | Last write UTC | SHA-256 |
|:--|:--|:--|:--|
| protocol/P5_PREDICTION_MODEL.json | 2026-12-11T15:00:16.407413+00:00 | 2026-12-11T15:00:16.407918+00:00 | 538a6e217c623df2504bc1a2e3f907f4be95cbb3009c5b20821da7ca4d46f896 |
| protocol/POLICY_FREEZE_SHA256.json | 2026-12-11T15:00:16.428453+00:00 | 2026-12-11T15:00:16.428453+00:00 | 6a939e1873d50d5099ca1f0abe3b6e6597b97cda5ab26697e25bed9f18411675 |
| runs/p5_generalization_01/manifest.json | 2026-12-11T15:00:25.094516+00:00 | 2026-12-11T15:30:14.394124+00:00 | 5432a8b055ca98bfffabb6616bd5b447c11e73d120d511ed8866033aee4a4dbb |
| runs/p5_generalization_01/runs.jsonl | 2026-12-11T15:00:28.797811+00:00 | 2026-12-11T15:30:14.378598+00:00 | 34880061bc9cb6c72fec95671697703614882f796fb3031a4ccfb84313ba78a2 |

The frozen policy file was created before the G1 manifest and first runs file. The current G1 manifest and runs hashes are post-run content hashes; their creation timestamps supply the local chronology. No .git directory exists in this workspace, so commit/log chronology is unavailable and is not claimed.

Calibration-only input hashes embedded in the frozen model match current copies:

- feedback.jsonl: 9ebbbd3974205810cc6e9df62a4209d9934c69198cc68877d9c1ba5f5920cb33
- manifest.json: 9e330a951daa7ca0b98b0270faaad4ea71733cda65f42c80b29d7dc1014cf483
- runs.jsonl: e3dccd5193bffdb6afa8357b14ad797c0d7d193108dc5df2b4294bf8e584ed92

Action candidates are B0, V1, V2; ties follow that order. S1 considers V1/V2 only. S4 uses actor-pooled false-negative repair when a stratum has no false-negative observations, otherwise zero if that pool is empty. These choices were frozen; the audit does not re-fit them.

Frozen eight-stratum S4 held-out J: 0.069097. A post-hoc four-stratum pooling sensitivity from the original canonical analysis: 0.076736. The latter is not a preregistered policy and is not counted as a prospective success. G1 has zero evaluator corrections, so original and audited held-out J values coincide.
