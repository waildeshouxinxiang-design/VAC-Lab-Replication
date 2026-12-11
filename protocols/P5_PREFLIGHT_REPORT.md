# P5 Startup Preflight

| Check | Result |
|---|---|
| Four role probes | 4/4 HTTP 200 and valid JSON |
| V1/A1 model | gpt-5.4-mini-2026-03-17 |
| V2/A2 model | deepseek-flash |
| Temperature | 0.2 in all outbound payloads |
| Response format | json_object in all outbound payloads |
| Credential handling | Runtime environment variables only |
| Native sandbox | AppContainer and suspended Job startup probe passed |
| Global attempt ledger | 4 reservations |
| Preflight API attempts | 4 |
| Protocol or transport failures | 0 |

Prompt tokens: 915. Completion tokens: 172.

No P5 task snapshots were sent in the synthetic preflight.
