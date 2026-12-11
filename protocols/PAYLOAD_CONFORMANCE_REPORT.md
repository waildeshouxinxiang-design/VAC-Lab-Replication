# Gate 2-R payload conformance report

Pre-network validator: `vaclab.models.validate_outbound_payload`. It runs after `build_payload` and before `urllib.request.Request`. A mismatch raises a fatal `RuntimeError` before any HTTP attempt.

| Role | Model | Temperature | Format | Provider fields | Cap |
| --- | --- | ---: | --- | --- | ---: |
| V1 | `gpt-5.4-mini-2026-03-17` | 0.2 | `json_object` | `reasoning_effort=none`, `service_tier=default` | `max_completion_tokens=1200` |
| A1 | `gpt-5.4-mini-2026-03-17` | 0.2 | `json_object` | `reasoning_effort=none`, `service_tier=default` | `max_completion_tokens=1800` |
| V2 | `deepseek-flash` | 0.2 | `json_object` | `thinking.type=disabled` | `max_tokens=1200` |
| A2 | `deepseek-flash` | 0.2 | `json_object` | `thinking.type=disabled` | `max_tokens=1800` |

The tests construct all four role payloads and reject modified temperature or cap values. Per-attempt telemetry records `requested_model`, `returned_model`, request/return service tier, request temperature, reasoning config, response format, SHA-256 of the exact serialized payload and message list, finish reason, HTTP status, token counts, latency, index, and failure kind. The telemetry hash test compares the emitted payload hash to the bytes passed to `urllib.request.Request`.
