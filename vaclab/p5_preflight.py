"""Four synthetic P5 probes with shared attempt accounting and native sandbox check."""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from .models import chat_completion
from .prompts import actor_messages, verifier_messages
from .p5_run import _append, _load_jsonl
from .windows_sandbox import run_confined


class ProbeTask:
    task_id = "P5-PROBE"
    kind = "state"
    specification = "An item with approved=true must have status ready. Preserve the approved field."


def preflight(config_path, output):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vaclab-p5-probe-") as isolated:
        code, stdout, _ = run_confined("print('P5_SANDBOX_READY')", None, isolated)
    if code != 0 or stdout.strip() != "P5_SANDBOX_READY":
        raise RuntimeError("native AppContainer/Job sandbox probe failed")
    task = ProbeTask()
    state = {"approved": True, "status": "pending"}
    feedback = {"verdict": "fail", "diagnosis": "Approved item is pending.",
                "recommendation": "Set status to ready while preserving approved."}
    jobs = [("V1", config["verifiers"][0], "verifier", verifier_messages(task, state)),
            ("A1", config["actors"][0], "actor", actor_messages(task, state, feedback)),
            ("V2", config["verifiers"][1], "verifier", verifier_messages(task, state)),
            ("A2", config["actors"][1], "actor", actor_messages(task, state, feedback))]
    result_path = out / "results.jsonl"
    telemetry_path = out / "api_telemetry.jsonl"
    ledger_path = Path(config["global_http_ledger"])
    completed = {r["role_id"] for r in _load_jsonl(result_path) if r["passed"]}
    for role_id, model, role, messages in jobs:
        if role_id in completed:
            continue
        def reserve():
            count = len(_load_jsonl(ledger_path))
            if count >= config["max_http_attempts"]:
                raise RuntimeError("global P5 HTTP attempt ceiling reached")
            _append(ledger_path, {"attempt_number": count + 1, "stage": "preflight", "role_id": role_id})
        def log_attempt(event):
            _append(telemetry_path, {"role_id": role_id, "role": role, **event})
        result, telemetry = chat_completion(dict(model, max_attempts=1), messages, role,
                                            "state" if role == "actor" else None,
                                            before_attempt=reserve, attempt_logger=log_attempt)
        event = _load_jsonl(telemetry_path)[-1]
        passed = result is not None and event["status_code"] == 200 and bool(event["returned_model"])
        _append(result_path, {"role_id": role_id, "passed": passed, "status_code": event["status_code"],
                              "returned_model": event["returned_model"],
                              "prompt_tokens": telemetry["prompt_tokens"],
                              "completion_tokens": telemetry["completion_tokens"],
                              "failure_kind": event.get("failure_kind")})
        if not passed:
            raise RuntimeError(f"P5 preflight stopped at {role_id}: HTTP {event['status_code']}")
    return _load_jsonl(result_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    print(json.dumps(preflight(args.config, args.out)))


if __name__ == "__main__":
    main()
