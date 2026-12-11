# Execution audit: bootstrap, Task 1 and Task 3

## Scope

Rebuilt the project from the supplied P2-A specification in the previously empty workspace. The file tree contains 22 listed files: 8 package modules, 3 configs, 2 protocol documents, 1 test module, 6 smoke artifacts, `.gitignore`, and this README. This is a reconstruction, not a byte-for-byte recovery of the cloud sandbox project.

## Implementation

- `tasks.py`, `evaluate.py`: 12 tasks, 24 snapshots, three independent groups per task, timed/cached code evaluation, and deterministic state checks.
- `prompts.py`, `models.py`: blind prompts, V1/V2 scripted mock behavior, optional Oracle, strict protocol validation, and stdlib Chat Completions transport with retries and telemetry.
- `worker.py`, `run.py`: isolated atomic actions, durable JSONL checkpoints, final-line recovery, config hash guard, verifier feedback sharing, and independent verifier/actor repetition controls.
- `analyze.py`: cell metrics and 2,000-iteration task-cluster bootstrap for D1, D2 and I12.
- `tests/test_vaclab.py`: nine checks covering snapshot invariants, prompt isolation, branch isolation, schema rejection, crossed analysis, resume, malformed JSON retry/fallback, persisted protocol failure, and Oracle isolation from the primary contrast.

## Observed Gate 1

- Python 3.11.9 embeddable runtime: 9/9 tests passed using a local `sys.path` insertion required by its `._pth` file.
- Installed Python 3.14.4: `python -m unittest discover -s tests -v` passed 9/9.
- `smoke_run/` and `runs/p2b_baseline_check/`: each produced 24 snapshots, 48 feedback rows, 288 run rows, `analysis.json`, and `cell_statistics.csv`.
- Mock final protocol compliance: 100%. Mock API requests, tokens, latency, and cost: zero by design.
- Mock contrasts: D1 = 0.083333, D2 = -0.083333, I12 = 0.166667. The compatible cells each show target repair rate 0.583333 and clean-state damage rate 0.083333; `analysis.json` decomposes the rank reversal into gain and damage differences. These deterministic results validate calculation plumbing only.

## Observed Task 3

The focused resume test removed one completed run record and appended a truncated JSON fragment. `--resume` recovered the record, kept 8 feedback rows, and returned the expected 32 actor rows without duplicates. Re-running the full baseline with `--resume` retained 48 feedback and 288 run rows. A mocked malformed response retried once; persistent invalid responses produced explicit protocol failures in `runs.jsonl`.

## Pending live gate

The P2-B/P3 configs are ready for preflight. The formal config includes the Oracle control; its actor arm raises the planned P3 API request count from 336 to 480 before retries. No live calls were made because `OPENAI_API_KEY` and `DEEPSEEK_API_KEY` were not supplied to this project. Gate 2 telemetry, empirical costs, and H-R2 findings cannot be claimed from mock data. The provided `$1.18` value remains a baseline estimate for the smaller non-Oracle matrix, not observed spend.
