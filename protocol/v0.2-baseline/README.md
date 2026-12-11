# VAC-Lab v0.2.0-local

Single-step Verifier–Actor Compatibility Laboratory. This local project was rebuilt from the supplied P2-A specification and upgraded for Gate 2. It uses only Python 3.10+ standard library modules. The v0.1 files are archived in `protocol/v0.1-baseline/`; `smoke_run/` remains unchanged.

## Run

From this directory, with a normal Python installation on `PATH`:

```powershell
python -m unittest discover -s tests -v
python -m vaclab.run --mode mock --config examples/config.json --out runs/p2b_baseline_check
python -m vaclab.analyze runs/p2b_baseline_check
```

The current machine also has an embeddable Python 3.11 whose `._pth` omits the current directory. Tests were run on that interpreter by inserting `.` into `sys.path`; the ordinary `-m` commands were run on installed Python 3.14.4.

`--resume` resumes an existing output directory with the same frozen configuration. A changed configuration is rejected. Finished feedback keys and actor keys are never repeated; a truncated final JSONL line is discarded and regenerated.

## Experiment matrix

The default mock config uses 12 tasks, two snapshots per task, V1/V2, A1/A2, one verifier sampling layer, and three actor repetitions: `24 × 2 × 1 = 48` feedback records and `48 × 2 × 3 = 288` actor rows. Set `verifier_repeats` and `actor_repeats` independently. A verifier response is cached for all actors and actor repetitions within its verifier layer.

Each task has three hidden check groups. Clean snapshots pass all groups; buggy snapshots fail exactly one target group. The task prompt contains only the public specification and current snapshot. Oracle uses evaluator results as a control and is excluded from the two-verifier contrast.

## Live configuration

`examples/config_p2b_pilot.json` covers C01 and S01 with 16 real Verifier and 64 Actor requests across V1, V2, B0, and Oracle. `examples/config_p3_formal.json` covers all 12 tasks and schedules 864 requests; P3 was **not run**. Both freeze endpoint, family, model, decoding, token limit, timeout, retries and output format. Set `OPENAI_API_KEY` and `DEEPSEEK_API_KEY` in the execution shell only. No keys are stored in files. The corrected Gate 2 outputs and reports are under `runs/pilot_calibration_01/` and `protocol/GATE2_CALIBRATION_REPORT.md`.

```powershell
python -m vaclab.run --mode live --config examples/config_p2b_pilot.json --out runs/pilot_calibration_01
python -m vaclab.analyze runs/pilot_calibration_01
```

OpenAI verifier responses request server-side JSON Schema. DeepSeek Chat Completions uses JSON mode. All responses also pass strict local validation. Actor responses use JSON mode plus strict local validation because patch values can be arbitrary JSON. Malformed or truncated responses are retried and failures are recorded in JSONL. Each live HTTP attempt is recorded in `api_telemetry.jsonl`; the pilot circuit breaker caps attempts at 163, leaving room for the 5 actual preflight calls under the 168 total ceiling.

The Gate 2 pilot passed its final row-level protocol audit. Token-based cost in `analysis.json` uses the frozen per-model input/output rates and includes corrective Oracle calls; it is not a provider invoice. See the calibration report for the six failure classes and 8-cell metrics.

The evaluator executes model-supplied Python in a timed child process, but this is not a security sandbox. Use only trusted endpoints and an isolated host for untrusted code.
