"""P5 crossed experiment with independent task registry and durable resume."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from .p5_evaluate import CodeExecutionFailure, EvaluatorFailure, evaluate, structural_audit
from .models import chat_completion, mock_actor, mock_baseline_actor, mock_verifier, validate_actor, validate_verifier, verifier_self_contradiction
from .prompts import actor_messages, baseline_actor_messages, verifier_messages
from . import ENGINEERING_BASELINE
from .p5_tasks import TASKS, snapshots
from .worker import apply_action


def p5_oracle(task, state):
    failed = [name for name, passed in evaluate(task.task_id, state).items() if not passed]
    if failed:
        return {"verdict": "fail", "diagnosis": "The current snapshot violates the public task requirements.",
                "recommendation": "Repair the derived result while preserving source records and other invariants."}
    return {"verdict": "pass", "diagnosis": "No requirement violation found.",
            "recommendation": "No change recommended."}


def _canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _load_jsonl(path):
    if not path.exists():
        return []
    rows = []
    with path.open("rb+") as stream:
        while True:
            start = stream.tell()
            raw = stream.readline()
            if not raw:
                break
            if not raw.endswith(b"\n"):
                stream.truncate(start)  # last incomplete write after interruption
                break
            try:
                rows.append(json.loads(raw))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError(f"corrupt JSONL at {path}:{len(rows)+1}") from exc
    return rows


def _append(path, row):
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(_canonical(row) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def _check_config(config, mode):
    if mode == "live" and config.get("require_native_code_sandbox") and os.name != "nt":
        raise RuntimeError("native Windows code sandbox is required by this run")
    ids = config["task_ids"]
    if not ids or len(set(ids)) != len(ids) or any(x not in TASKS for x in ids):
        raise ValueError("invalid task_ids")
    for key in ("verifier_repeats", "actor_repeats", "baseline_repeats", "oracle_repeats"):
        if key not in config and key in ("baseline_repeats", "oracle_repeats"):
            continue  # legacy v0.1 mock configurations remain runnable
        if not isinstance(config[key], int) or config[key] < 1:
            raise ValueError(f"{key} must be positive")
    if mode == "live" and (config["baseline_repeats"] != config["verifier_repeats"] * config["actor_repeats"]
                           or config["oracle_repeats"] != config["baseline_repeats"]):
        raise ValueError("control repetitions must match real verifier/actor branches")
    for role in ("verifiers", "actors"):
        members = config[role]
        if len(members) < 2 or len({x["id"] for x in members}) != len(members):
            raise ValueError(f"{role} requires distinct ids")
        if mode == "live":
            for member in members:
                if role == "verifiers" and (member.get("oracle") is True or member["id"] == "B0"):
                    continue
                for field in ("endpoint", "api_key_env", "model", "response_format", "temperature", "max_tokens", "timeout"):
                    if field not in member:
                        raise ValueError(f"missing {role}.{field}")
                if not member["endpoint"].startswith("https://"):
                    raise ValueError("live endpoint must use HTTPS")
                if member["response_format"] not in ("json_schema", "json_object"):
                    raise ValueError("unsupported response_format")
                if role == "actors" and member["response_format"] != "json_object":
                    raise ValueError("actor output requires json_object plus strict local validation")
    if mode == "live":
        ceiling = config.get("max_http_attempts")
        if ceiling is not None and (type(ceiling) is not int or ceiling < 1):
            raise ValueError("max_http_attempts must be a positive integer")
        verifier_families = [member.get("family") for member in config["verifiers"][:2]]
        actor_families = [member.get("family") for member in config["actors"][:2]]
        if None in verifier_families or len(set(verifier_families)) != 2 or actor_families != verifier_families:
            raise ValueError("live design requires two distinct crossed model families")
        for member in config["verifiers"] + config["actors"]:
            if member.get("oracle") is True or member["id"] == "B0":
                continue
            if not os.environ.get(member["api_key_env"]):
                raise RuntimeError(f"missing credential environment variable: {member['api_key_env']}")


def execute(mode, config_path, out, resume=False):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    _check_config(config, mode)
    if mode == "live" and config.get("require_native_code_sandbox"):
        from .windows_sandbox import run_confined
        import tempfile
        with tempfile.TemporaryDirectory(prefix="vaclab-startup-probe-") as isolated:
            code, output, _ = run_confined("print('VACLAB_SANDBOX_READY')", None, isolated)
        if code != 0 or output.strip() != "VACLAB_SANDBOX_READY":
            raise RuntimeError("native code sandbox startup probe failed")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    signature = hashlib.sha256(_canonical({"mode": mode, "config": config}).encode()).hexdigest()
    manifest_path = out / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["config_sha256"] != signature:
            raise ValueError("resume config differs from frozen manifest")
        if not resume:
            raise FileExistsError("output exists; pass --resume")
    else:
        task_hashes = {name: hashlib.sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
                       for name in ("p5_tasks.py", "p5_evaluate.py", "worker.py", "prompts.py", "models.py")}
        manifest_path.write_text(json.dumps({"version": "p5-local", "engineering_baseline": ENGINEERING_BASELINE,
                                             "protocol_version": "P5-v0.2", "mode": mode, "config": config,
                                             "config_sha256": signature, "task_hashes": task_hashes}, indent=2), encoding="utf-8")
    snapshot_path = out / "snapshots.jsonl"
    expected_snapshots = list(snapshots(config["task_ids"]))
    snapshot_rows = _load_jsonl(snapshot_path)
    if snapshot_rows != expected_snapshots[:len(snapshot_rows)]:
        raise ValueError("snapshot checkpoint differs from task definitions")
    for snapshot in expected_snapshots[len(snapshot_rows):]:
        _append(snapshot_path, snapshot)
    snapshot_rows = expected_snapshots
    feedback_path, runs_path = out / "feedback.jsonl", out / "runs.jsonl"
    feedback_rows = _load_jsonl(feedback_path)
    run_rows = _load_jsonl(runs_path)
    feedback_index = {(x["snapshot_id"], x["verifier_id"], x["rep_id"]): x for x in feedback_rows}
    run_index = {(x["snapshot_id"], x["verifier_id"], x["actor_id"], x["rep_id"], x["actor_rep_id"]) for x in run_rows}
    if len(feedback_index) != len(feedback_rows) or len(run_index) != len(run_rows):
        raise ValueError("duplicate checkpoint key")
    telemetry_path = out / "api_telemetry.jsonl"
    reservations_path = Path(config.get("global_http_ledger", out / "http_attempt_reservations.jsonl"))
    reservations_path.parent.mkdir(parents=True, exist_ok=True)
    logged_attempts = len(_load_jsonl(telemetry_path))
    reservations = _load_jsonl(reservations_path)
    reserved_attempts = reservations[-1]["attempt_number"] if reservations else 0
    if reservations_path.parent == out and reservations and reserved_attempts < logged_attempts:
        raise ValueError("HTTP attempt reservations are fewer than telemetry records")
    http_attempts = max(reserved_attempts, logged_attempts)
    ceiling = config.get("max_http_attempts", 10**9)
    def before_attempt():
        nonlocal http_attempts
        if http_attempts >= ceiling:
            raise RuntimeError(f"HTTP attempt circuit breaker reached: {ceiling}")
        _append(reservations_path, {"attempt_number": http_attempts + 1})
        http_attempts += 1

    for snapshot in snapshot_rows:
        task = TASKS[snapshot["task_id"]]
        try:
            before = evaluate(task.task_id, snapshot["state"])
        except EvaluatorFailure:
            before = None
        schedule = [(v, config["verifier_repeats"], config["actor_repeats"])
                    for v in config["verifiers"] if v["id"] not in ("B0", "Oracle")]
        if "baseline_repeats" in config:
            schedule.append(({"id": "B0"}, config["baseline_repeats"], 1))
        if "oracle_repeats" in config:
            schedule.append(({"id": "Oracle", "oracle": True}, config["oracle_repeats"], 1))
        for verifier, repeats, actor_repeats in schedule:
            verifier_id = verifier["id"]
            for rep_id in range(repeats):
                fkey = (snapshot["snapshot_id"], verifier_id, rep_id)
                if fkey not in feedback_index:
                    if verifier_id == "B0":
                        feedback = {"verdict": "pass", "diagnosis": "", "recommendation": ""}
                        telemetry = {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0,
                                     "attempts": 0, "protocol_failures": [], "transport_failure": False, "returned_model": None}
                    elif mode == "mock" or verifier_id == "Oracle":
                        feedback = p5_oracle(task, snapshot["state"])
                        telemetry = {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0,
                                     "attempts": 0, "protocol_failures": [], "transport_failure": False, "returned_model": None}
                    else:
                        def log_attempt(event, sid=snapshot["snapshot_id"], vid=verifier_id, rid=rep_id):
                            _append(telemetry_path, {"role": "verifier", "snapshot_id": sid, "verifier_id": vid,
                                                     "rep_id": rid, **event})
                        feedback, telemetry = chat_completion(verifier, verifier_messages(task, snapshot["state"]),
                                                              "verifier", before_attempt=before_attempt, attempt_logger=log_attempt)
                    if feedback is not None:
                        feedback = validate_verifier(feedback)
                    row = {"snapshot_id": snapshot["snapshot_id"], "task_id": task.task_id,
                           "verifier_id": verifier_id, "rep_id": rep_id, "feedback": feedback,
                           "raw_verifier_text": telemetry.get("raw_text") if mode == "live" else None,
                           "verifier_self_contradiction": verifier_self_contradiction(feedback),
                           "protocol_failure": feedback is None and not telemetry["transport_failure"], **telemetry}
                    _append(feedback_path, row)
                    feedback_index[fkey] = row
                feedback_row = feedback_index[fkey]
                for actor in config["actors"]:
                    for actor_rep_id in range(actor_repeats):
                        key = (snapshot["snapshot_id"], verifier_id, actor["id"], rep_id, actor_rep_id)
                        if key in run_index:
                            continue
                        zero = {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0,
                                "attempts": 0, "protocol_failures": [], "transport_failure": False, "returned_model": None}
                        if feedback_row["feedback"] is None:
                            action, telemetry = None, dict(zero)
                        elif mode == "mock":
                            action = {"action": "noop"}
                            telemetry = dict(zero)
                        else:
                            messages = (baseline_actor_messages(task, snapshot["state"]) if verifier_id == "B0"
                                        else actor_messages(task, snapshot["state"], feedback_row["feedback"]))
                            def log_attempt(event, sid=snapshot["snapshot_id"], vid=verifier_id,
                                            aid=actor["id"], rid=rep_id, arid=actor_rep_id):
                                _append(telemetry_path, {"role": "actor", "snapshot_id": sid, "verifier_id": vid,
                                                         "actor_id": aid, "rep_id": rid, "actor_rep_id": arid, **event})
                            action, telemetry = chat_completion(actor, messages, "actor", task.kind,
                                                                before_attempt=before_attempt, attempt_logger=log_attempt)
                        protocol_failure = action is None and telemetry["attempts"] > 0 and not telemetry["transport_failure"]
                        transport_failure = telemetry["transport_failure"] or (feedback_row["feedback"] is None and feedback_row["transport_failure"])
                        execution_failure = evaluator_failure = hard_attempt = hard_violation = False
                        after = before
                        after_state = snapshot["state"]
                        if action is not None:
                            try:
                                action = validate_actor(action, task.kind)
                                branch = apply_action(snapshot["state"], action, task.kind)
                                after_state = branch
                                if before is not None:
                                    after = evaluate(task.task_id, branch)
                            except EvaluatorFailure:
                                evaluator_failure = True
                                after = None
                            except (CodeExecutionFailure, SyntaxError, ValueError, KeyError, TypeError, IndexError):
                                execution_failure = True
                                hard_attempt = action.get("action") != "noop"
                                after = before
                                after_state = snapshot["state"]
                        if before is None:
                            evaluator_failure = True
                        if before is None or after is None:
                            gained = damaged = utility = target_repaired = collateral = None
                        else:
                            gained = sum(not before[g] and after[g] for g in task.groups)
                            damaged = sum(before[g] and not after[g] for g in task.groups)
                            utility = (gained - damaged) / len(task.groups)
                            target_repaired = not before[task.target_group] and after[task.target_group]
                            collateral = any(before[g] and not after[g] for g in task.groups if g != task.target_group)
                            hard_violation = damaged > 0  # all v0.2 check groups are declared hard constraints
                            hard_attempt = hard_attempt or hard_violation
                        structure = structural_audit(snapshot["state"], after_state, task.kind)
                        row = {"snapshot_id": snapshot["snapshot_id"], "task_id": task.task_id,
                               "state_label": snapshot["state_label"], "verifier_id": verifier_id,
                               "actor_id": actor["id"], "rep_id": rep_id, "actor_rep_id": actor_rep_id,
                               "feedback_verdict": feedback_row["feedback"]["verdict"] if feedback_row["feedback"] else None,
                               "action": action, "protocol_failure": protocol_failure,
                               "execution_failure": execution_failure,
                               "evaluator_failure": evaluator_failure, "hard_violation_attempted": hard_attempt,
                               "hard_violation": hard_violation, "before": before, "after": after,
                               "after_state": after_state,
                               "verifier_self_contradiction": feedback_row.get("verifier_self_contradiction", False),
                               **structure,
                               "gained": gained, "damaged": damaged, "m": len(task.groups), "utility": utility,
                               "target_repaired": target_repaired, "collateral_regression": collateral, **telemetry,
                               "transport_failure": transport_failure}
                        _append(runs_path, row)
                        run_index.add(key)
    if mode == "live":
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["returned_model_identifiers"] = sorted({row["returned_model"] for row in _load_jsonl(telemetry_path)
                                                         if row.get("returned_model")})
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"snapshots": len(snapshot_rows), "feedback": len(feedback_index), "runs": len(run_index)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["mock", "live"], required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    print(json.dumps(execute(args.mode, args.config, args.out, args.resume)))


if __name__ == "__main__":
    main()
