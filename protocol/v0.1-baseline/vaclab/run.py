"""Crossed, cached, single-step experiment with durable idempotent resume."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from .evaluate import evaluate
from .models import chat_completion, mock_actor, mock_verifier, validate_actor, validate_verifier
from .prompts import actor_messages, verifier_messages
from .tasks import TASKS, snapshots
from .worker import apply_action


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
    ids = config["task_ids"]
    if not ids or len(set(ids)) != len(ids) or any(x not in TASKS for x in ids):
        raise ValueError("invalid task_ids")
    for key in ("verifier_repeats", "actor_repeats"):
        if not isinstance(config[key], int) or config[key] < 1:
            raise ValueError(f"{key} must be positive")
    for role in ("verifiers", "actors"):
        members = config[role]
        if len(members) < 2 or len({x["id"] for x in members}) != len(members):
            raise ValueError(f"{role} requires distinct ids")
        if mode == "live":
            for member in members:
                if role == "verifiers" and member.get("oracle") is True:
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
        verifier_families = [member.get("family") for member in config["verifiers"][:2]]
        actor_families = [member.get("family") for member in config["actors"][:2]]
        if None in verifier_families or len(set(verifier_families)) != 2 or actor_families != verifier_families:
            raise ValueError("live design requires two distinct crossed model families")
        for member in config["verifiers"] + config["actors"]:
            if member.get("oracle") is True:
                continue
            if not os.environ.get(member["api_key_env"]):
                raise RuntimeError(f"missing credential environment variable: {member['api_key_env']}")


def execute(mode, config_path, out, resume=False):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    _check_config(config, mode)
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
        manifest_path.write_text(json.dumps({"version": "0.1.0", "mode": mode, "config": config,
                                             "config_sha256": signature}, indent=2), encoding="utf-8")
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
    for snapshot in snapshot_rows:
        task = TASKS[snapshot["task_id"]]
        before = evaluate(task.task_id, snapshot["state"])
        for verifier in config["verifiers"]:
            for rep_id in range(config["verifier_repeats"]):
                fkey = (snapshot["snapshot_id"], verifier["id"], rep_id)
                if fkey not in feedback_index:
                    if mode == "mock" or verifier.get("oracle") is True:
                        feedback = mock_verifier(task, snapshot["state"], verifier["id"], rep_id,
                                                 verifier["id"].lower() == "oracle")
                        telemetry = {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0,
                                     "attempts": 1, "protocol_failures": []}
                    else:
                        feedback, telemetry = chat_completion(verifier, verifier_messages(task, snapshot["state"]), "verifier")
                    if feedback is not None:
                        feedback = validate_verifier(feedback)
                    row = {"snapshot_id": snapshot["snapshot_id"], "task_id": task.task_id,
                           "verifier_id": verifier["id"], "rep_id": rep_id, "feedback": feedback,
                           "protocol_failure": feedback is None, **telemetry}
                    _append(feedback_path, row)
                    feedback_index[fkey] = row
                feedback_row = feedback_index[fkey]
                for actor in config["actors"]:
                    for actor_rep_id in range(config["actor_repeats"]):
                        key = (*fkey[:2], actor["id"], rep_id, actor_rep_id)
                        if key in run_index:
                            continue
                        if feedback_row["feedback"] is None:
                            action, telemetry = None, {"prompt_tokens": 0, "completion_tokens": 0,
                                                       "latency_ms": 0, "attempts": 0, "protocol_failures": ["verifier protocol failure"]}
                        elif mode == "mock":
                            action = mock_actor(task, snapshot["state"], feedback_row["feedback"], actor["id"])
                            telemetry = {"prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0,
                                         "attempts": 1, "protocol_failures": []}
                        else:
                            action, telemetry = chat_completion(actor, actor_messages(task, snapshot["state"],
                                                                                       feedback_row["feedback"]), "actor", task.kind)
                        failure = action is None
                        after = before
                        if action is not None:
                            try:
                                action = validate_actor(action, task.kind)
                                after = evaluate(task.task_id, apply_action(snapshot["state"], action, task.kind))
                            except (ValueError, KeyError, TypeError, IndexError) as exc:
                                failure = True
                                telemetry["protocol_failures"].append(type(exc).__name__ + ": " + str(exc)[:200])
                        gained = sum(not before[g] and after[g] for g in task.groups)
                        damaged = sum(before[g] and not after[g] for g in task.groups)
                        row = {"snapshot_id": snapshot["snapshot_id"], "task_id": task.task_id,
                               "state_label": snapshot["state_label"], "verifier_id": verifier["id"],
                               "actor_id": actor["id"], "rep_id": rep_id, "actor_rep_id": actor_rep_id,
                               "feedback_verdict": feedback_row["feedback"]["verdict"] if feedback_row["feedback"] else None,
                               "action": action, "protocol_failure": failure, "before": before, "after": after,
                               "gained": gained, "damaged": damaged, "m": len(task.groups),
                               "utility": (gained - damaged) / len(task.groups),
                               "target_repaired": not before[task.target_group] and after[task.target_group],
                               "collateral_regression": any(before[g] and not after[g] for g in task.groups if g != task.target_group),
                               "hard_violation": failure or damaged > 0, **telemetry}
                        _append(runs_path, row)
                        run_index.add(key)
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
