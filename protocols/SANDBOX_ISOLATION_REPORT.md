# Code evaluator isolation report

The C01–C06 evaluator executes candidate `solve` code in a child process; expected outputs and check-group assertions stay in the parent.

| Layer / probe | Observed check |
| --- | --- |
| Interpreter and directory | Child launches with `-I -S` in an ephemeral empty directory outside the workspace. |
| Windows OS controls | Child is assigned to a Job object with active-process limit 1 and process-memory limit 256 MiB; `CREATE_NO_WINDOW` is set. Successful ordinary evaluations exercise Job assignment. A 100-million-element allocation produced `MemoryError` instead of consuming host memory. |
| Runtime builtins | Candidate namespace contains only computational primitives; `open`, `__import__`, `exec`, `eval`, and `compile` are absent. File-read and import probes fail with `CodeExecutionFailure`. |
| Audit hook | Installed before candidate execution; denies file, OS, process, registry, ctypes, socket, and HTTP event families. Socket and subprocess probes fail. |
| Credentials | Child environment passes only system root, Windows directory and PATH; a candidate attempt to import `os` and read `OPENAI_API_KEY` fails. Both API variables are absent from child environment. |
| Time and evaluator immutability | Infinite-loop probe times out at five seconds with `EvaluatorFailure`; parent-only assertions are not present in the child payload. |

The exploit probes run in the unit suite on Python 3.11.9 and 3.14.4. Windows Job assignment occurs just after child creation, so a narrow startup race exists. This is layered containment for the experiment, not a complete security boundary against arbitrary hostile Python or filesystem access under the host account.
