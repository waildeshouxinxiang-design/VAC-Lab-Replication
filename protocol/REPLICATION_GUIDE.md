# VAC-Lab P6 replication guide

## Exact offline reanalysis

From `VAC-Lab-Replication/`, run `python reanalysis.py` using Python 3.11 or newer. The script uses the standard library, reads only `raw_data/`, recomputes the canonical metrics, compares the resulting JSON object exactly with `canonical_metrics/P6_CANONICAL_METRICS.json`, and regenerates six SVG/PDF figure pairs and eight CSV/LaTeX table pairs. It writes `audit/offline_reanalysis.json`. No API keys, network, or LLM calls are needed. The raw input hashes are in `audit/SHA256.json`; the source-side inventory is `protocol/REPLICATION_SHA256.json`.

The package is a **candidate archive**, not a public release. The offline path reproduces analysis from recorded model outputs. It does not reproduce the stochastic model responses themselves or validate all task requirements by independent humans. All numerical displays derive from the canonical file; the canonical file derives from the raw JSONL and the three frozen policy inputs in `raw_data/protocol/`.

## Fresh live replication (documented, not executed in P6)

A new live run would require explicit spending authorization, valid provider credentials supplied only through environment variables, and the model endpoints supported by `models/`. Install Python 3.11, inspect `environment/` configs for model IDs and `api_key_env` names, inspect `protocols/` for split and run order, then use the archived run programs in `analysis/` in the order P2 calibration, P3, P4, P5 calibration, and held-out G1/G2/G3. Run outputs must be written to **new** directories. Confirm provider model version, decoding parameters, response-format support, and expense ceiling before any live request. A live rerun is a new experiment and need not reproduce exact stochastic branch text. P6 performed zero such requests.

## Structure and interpretation

- `task_suite/`, `stimuli/`, `models/`, `evaluators/`, and `environment/`: task definitions, interventions, adapters, executor and evaluator, and frozen configuration copies.
- `raw_data/`: frozen runs and mock/pilot data. Formal inference uses P3--P5 live branches only. HTTP attempts, feedback records, and branch outcomes have distinct denominators.
- `analysis/`: offline recomputation plus original phase scripts; `figure_scripts/` uses the canonical JSON only.
- `manuscript/`: TeX, compiled PDF, bibliography, and generated display files.
- `protocols/`: reconciliation, deviations, literature and claim boundaries.

For policy interpretation, S4 and S3-Matched are algebraically equivalent under the frozen plug-in estimator. The four-stratum result is post-hoc sensitivity, while eight strata were frozen before G1. The raw G3 flag `hard_violation` is a **branch** flag; check-group damage is tabulated separately.
