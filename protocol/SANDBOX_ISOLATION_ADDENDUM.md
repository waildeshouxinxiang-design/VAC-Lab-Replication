# Native Windows sandbox isolation addendum

The P3 code evaluator uses `vaclab/windows_sandbox.py`, with no external Python packages. Docker and WSL were not available on this host. This addendum records the native boundary and offline evidence; it is not a claim that arbitrary Python or Windows kernel vulnerabilities are impossible.

## Boundary

1. A fresh AppContainer profile is created with `CreateAppContainerProfile`; `SECURITY_CAPABILITIES` has `CapabilityCount=0`, so no Internet client or private-network capability is granted. `PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES` is passed to `CreateProcessW` through `STARTUPINFOEX`.
2. Only a temporary copy of the Python 3.11 embeddable runtime is used. `SetNamedSecurityInfoW` adds the AppContainer SID read/execute ACE to that temporary runtime and the ephemeral working directory. It never changes the ACL of the installed Python runtime, user documents, project source, or prior run artifacts. The child receives only an allowlisted environment and inherited stdin/stdout handles; both API credential variables are excluded.
3. The child is created with `CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW`. Before `ResumeThread`, it is assigned to a Job with active-process limit 1, process-memory limit 256 MiB, kill-on-close, and UI restrictions. If any creation or assignment step fails, it is terminated without running generated code. A five-second wall-clock timeout terminates the Job.
4. The existing `python -I -S`, restricted `__builtins__`, audit hook, independent check groups, and evaluation cache remain in place. These Python-level controls are defense in depth and are not the OS isolation proof.

## Offline probes

The `tests/test_windows_sandbox.py` probes execute ordinary Python **before** installing the evaluator audit hook. They confirm the child reports `TokenIsAppContainer=1` and `IsProcessInJob=1` on its first executed code; reading a Desktop workspace file outside the ephemeral directory raises `PermissionError`; the credential variables are absent; an external TCP connection returns Winsock access denied 10013; a subprocess cannot be created; 512 MiB allocation is denied or the process is terminated; and an infinite loop is killed at the time limit. Socket object construction and same-container loopback bind are not treated as proof of external network access: the actual outbound connection is denied by the OS.

The existing `test_frozen_snapshot_invariants` evaluates all 24 clean/buggy snapshots and checks exactly the same pass/fail pattern as v0.2.1: all 12 clean snapshots pass all three groups, and each buggy snapshot fails exactly its target group. On this host, Python 3.11.9 and 3.14.4 each passed 22/22 tests, including all five native boundary probes. The task, prompt, model, worker, preflight, and replay files still match their v0.2.1 SHA-256 values. The new P3 baseline is recorded separately in `BASELINE_SHA256_P3.json`.

Microsoft documents the [AppContainer security-capability launch path](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer), [AppContainer network isolation](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation), [suspended-thread behavior](https://learn.microsoft.com/en-us/windows/desktop/ProcThread/suspending-thread-execution), and [Job assignment semantics](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject).
