"""Four one-attempt Gate 2.1 API probes outside the pilot run directory."""

import argparse
import json
from pathlib import Path

from .models import chat_completion
from .prompts import actor_messages, verifier_messages
from .run import _append, _load_jsonl
from .tasks import Task


def preflight(config_path, out):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    log = out / "api_telemetry.jsonl"
    result_path = out / "results.jsonl"
    toy = Task("TOY", "state", "A ready item has status ready. Change only status if needed.",
               {"status": "ready"}, {"status": "pending"}, "status", ("status",))
    jobs = [("V1", config["verifiers"][0], "verifier", verifier_messages(toy, toy.buggy)),
            ("A1", config["actors"][0], "actor", actor_messages(toy, toy.buggy,
                {"verdict": "fail", "diagnosis": "status pending", "recommendation": "Set status to ready"})),
            ("V2", config["verifiers"][1], "verifier", verifier_messages(toy, toy.buggy)),
            ("A2", config["actors"][1], "actor", actor_messages(toy, toy.buggy,
                {"verdict": "fail", "diagnosis": "status pending", "recommendation": "Set status to ready"}))]
    completed = {row["role_id"] for row in _load_jsonl(result_path) if row["passed"]}
    for role_id, model, role, messages in jobs:
        if role_id in completed:
            continue
        probe = dict(model, max_attempts=1)
        def log_attempt(event):
            _append(log, {"role_id": role_id, "role": role, **event})
        output, telemetry = chat_completion(probe, messages, role, "state" if role == "actor" else None,
                                            attempt_logger=log_attempt)
        attempts = _load_jsonl(log)
        event = attempts[-1]
        passed = output is not None and event["status_code"] == 200 and bool(event["returned_model"])
        _append(result_path, {"role_id": role_id, "passed": passed, "status_code": event["status_code"],
                              "returned_model": event["returned_model"],
                              "error": event.get("error"), "prompt_tokens": telemetry["prompt_tokens"],
                              "completion_tokens": telemetry["completion_tokens"]})
        if not passed:
            raise RuntimeError(f"Gate 2.1 stopped at {role_id}: HTTP {event['status_code']}: {event.get('error')}")
    return _load_jsonl(result_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    print(json.dumps(preflight(args.config, args.out)))


if __name__ == "__main__":
    main()
