# v0.2.0-local change log

- Preserved v0.1 source/config/test copies and all `smoke_run/` artifacts.
- Added B0 independent actor baseline and matched Oracle controls; 8-cell analysis and incremental utility.
- Separated six failure types and nullable utility on evaluator failure.
- Added child environment scrubbing, temporary working directory, socket blocking, and timeout errors.
- Added provider-specific Chat Completions payloads, per-attempt telemetry, returned model capture, and HTTP attempt circuit breaker.
- Froze pilot at 80 scheduled requests and P3 configuration at 864 scheduled requests; P3 will not run in this Gate 2 task.
- Added preflight module, protocol documents, SHA-256 baseline metadata, and expanded tests.
