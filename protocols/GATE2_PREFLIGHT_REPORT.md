# Gate 2.1 preflight report

Result: **PASS after one protocol retry**. The first A1 response returned HTTP 200 but failed strict Actor payload validation. Actor JSON instructions were made explicit; the A1 retry then passed. The stop condition for model ID rejection, parameter incompatibility, or authentication failure was not triggered. All four frozen model/role probes passed; no model ID was changed.

| Checklist item | Result |
| --- | --- |
| 1. Expanded unit suite | PASS, 12/12 on Python 3.14.4 |
| 2. V1 toy Verifier | PASS, HTTP 200, `gpt-5.4-mini-2026-03-17` |
| 3. A1 toy Actor | PASS on retry, HTTP 200, same returned model |
| 4. V2 toy Verifier | PASS, HTTP 200, `deepseek-flash` |
| 5. A2 toy Actor | PASS, HTTP 200, same returned model |
| 6. Strict JSON and role schema | PASS for all four final role responses |
| 7. Token and latency telemetry | PASS, all 5 HTTP attempts recorded in `runs/preflight_gate2_1/api_telemetry.jsonl` |
| 8. Credential containment | PASS, key pattern scan found no value in preflight logs/configs/reports |
| 9. Request ceiling | PASS, 5 preflight attempts plus pilot circuit breaker 163 = 168 maximum |

The five attempts used 752 prompt tokens and 189 completion tokens. Returned models matched the frozen identifiers. `runs/preflight_gate2_1/results.jsonl` preserves the failed A1 attempt and the successful retry. No pilot artifacts were created during preflight.
