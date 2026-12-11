"""Strict JSON protocol and stdlib Chat Completions transport."""

from __future__ import annotations

import json
import hashlib
import re
import os
import time
import urllib.error
import urllib.request


class ProtocolError(ValueError):
    pass


def validate_verifier(value):
    if not isinstance(value, dict) or set(value) != {"verdict", "diagnosis", "recommendation"}:
        raise ProtocolError("verifier keys")
    if value["verdict"] not in ("pass", "fail") or not all(isinstance(value[k], str) for k in ("diagnosis", "recommendation")):
        raise ProtocolError("verifier values")
    return value


def verifier_self_contradiction(feedback):
    if not feedback or feedback.get("verdict") != "fail":
        return False
    text = (feedback.get("diagnosis", "") + " " + feedback.get("recommendation", "")).lower()
    return bool(re.search(r"\b(no (?:change|bug|fix|revision|modification|issue|problem) (?:is )?(?:needed|required|necessary)|nothing to (?:change|fix)|already correct)\b", text))


def validate_actor(value, kind):
    if not isinstance(value, dict) or value.get("action") not in ("noop", "patch", "replace_code"):
        raise ProtocolError("actor action")
    if set(value) == {"action", "code", "operations"}:
        if value["action"] == "noop" and value["code"] is None and value["operations"] is None:
            value = {"action": "noop"}
        elif value["action"] == "replace_code" and value["operations"] is None:
            value = {"action": "replace_code", "code": value["code"]}
        elif value["action"] == "patch" and value["code"] is None:
            value = {"action": "patch", "operations": value["operations"]}
    action = value["action"]
    if action == "noop" and set(value) == {"action"}:
        return value
    if action == "replace_code" and kind == "code" and set(value) == {"action", "code"} and isinstance(value["code"], str):
        return value
    if action == "patch" and kind == "state" and set(value) == {"action", "operations"} and isinstance(value["operations"], list):
        for op in value["operations"]:
            if (not isinstance(op, dict) or op.get("op") not in ("set", "remove", "append")
                    or not isinstance(op.get("path"), list) or not op["path"]
                    or any(not isinstance(x, (str, int)) for x in op["path"])
                    or set(op) != ({"op", "path"} if op["op"] == "remove" else {"op", "path", "value"})):
                raise ProtocolError("patch operation")
        return value
    raise ProtocolError("actor payload")


def schema(role, kind=None):
    if role != "verifier":
        raise ValueError("server JSON schema is available only for verifier responses")
    properties = {"verdict": {"type": "string", "enum": ["pass", "fail"]},
                  "diagnosis": {"type": "string"}, "recommendation": {"type": "string"}}
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


def build_payload(model, messages, role, kind=None):
    response_format = ({"type": "json_schema", "json_schema": {"name": role, "strict": True, "schema": schema(role, kind)}}
                       if model["response_format"] == "json_schema" else {"type": "json_object"})
    payload = {"model": model["model"], "messages": messages, "response_format": response_format}
    if model.get("family") == "OpenAI":
        payload["temperature"] = model["temperature"]
        payload["max_completion_tokens"] = model["max_tokens"]
        payload["reasoning_effort"] = model.get("reasoning_effort", "none")
        payload["service_tier"] = model["service_tier"]
    else:
        payload["max_tokens"] = model["max_tokens"]
        payload["thinking"] = {"type": model.get("thinking", "disabled")}
        payload["temperature"] = model["temperature"]
    return payload


def validate_outbound_payload(payload, model, role):
    """Fatal pre-network gate for frozen Gate 2-R payload fields."""
    expected_model = "gpt-5.4-mini-2026-03-17" if model.get("family") == "OpenAI" else "deepseek-flash"
    expected_keys = ({"model", "messages", "temperature", "reasoning_effort", "service_tier",
                      "max_completion_tokens", "response_format"} if model.get("family") == "OpenAI" else
                     {"model", "messages", "temperature", "thinking", "max_tokens", "response_format"})
    cap_key = "max_completion_tokens" if model.get("family") == "OpenAI" else "max_tokens"
    cap = 1200 if role == "verifier" else 1800
    valid = (set(payload) == expected_keys and payload.get("model") == expected_model
             and payload.get("temperature") == 0.2 and payload.get("response_format") == {"type": "json_object"}
             and payload.get(cap_key) == cap and isinstance(payload.get("messages"), list))
    if model.get("family") == "OpenAI":
        valid = valid and payload.get("reasoning_effort") == "none" and payload.get("service_tier") == "default"
    else:
        valid = valid and payload.get("thinking") == {"type": "disabled"}
    if not valid:
        raise RuntimeError("Gate 2-R outbound payload violates frozen v0.2.1 parameters")
    return payload


def chat_completion(model, messages, role, kind=None, before_attempt=None, attempt_logger=None):
    """Return (parsed object or None, telemetry). Retry malformed outputs, then log failure."""
    url = model["endpoint"].rstrip("/") + "/chat/completions"
    key = os.environ.get(model["api_key_env"], "")
    if not key:
        raise RuntimeError(f"missing credential environment variable: {model['api_key_env']}")
    payload = build_payload(model, messages, role, kind)
    validate_outbound_payload(payload, model, role)
    payload_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    payload_sha256 = hashlib.sha256(payload_bytes).hexdigest()
    prompt_sha256 = hashlib.sha256(json.dumps(payload["messages"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
    request_fields = {"requested_model": payload["model"], "request_temperature": payload["temperature"],
                      "request_reasoning_config": payload.get("reasoning_effort") or payload.get("thinking"),
                      "request_response_format": payload["response_format"],
                      "request_service_tier": payload.get("service_tier"),
                      "request_payload_sha256": payload_sha256, "prompt_sha256": prompt_sha256}
    failures = []
    prompt_tokens = completion_tokens = 0
    elapsed = 0.0
    returned_model = None
    returned_service_tier = None
    finish_reason = None
    raw_text = None
    failure_kind = None
    for attempt in range(model.get("max_attempts", 2)):
        if before_attempt:
            before_attempt()
        started = time.perf_counter()
        status_code = None
        used_prompt = used_completion = 0
        try:
            request = urllib.request.Request(url, data=payload_bytes,
                                             headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            with urllib.request.urlopen(request, timeout=model["timeout"]) as response:
                status_code = getattr(response, "status", 200)
                body = json.load(response)
            usage = body.get("usage") or {}
            used_prompt = usage.get("prompt_tokens") or 0
            used_completion = usage.get("completion_tokens") or 0
            prompt_tokens += used_prompt
            completion_tokens += used_completion
            returned_model = body.get("model")
            returned_service_tier = body.get("service_tier")
            choice = body["choices"][0]
            finish_reason = choice.get("finish_reason")
            if finish_reason != "stop":
                raise ProtocolError(f"finish_reason={choice.get('finish_reason')}")
            content = choice["message"]["content"]
            raw_text = content
            parsed = json.loads(content)
            try:
                parsed = validate_verifier(parsed) if role == "verifier" else validate_actor(parsed, kind)
            except ProtocolError as exc:
                raise ProtocolError(f"{exc}; response={content[:300]}") from exc
            duration = (time.perf_counter() - started) * 1000
            elapsed += duration
            if attempt_logger:
                attempt_logger({"attempt_index": attempt + 1, "status_code": status_code,
                                "returned_model": returned_model, "prompt_tokens": used_prompt,
                                "completion_tokens": used_completion, "latency_ms": round(duration, 2),
                                "failure_kind": None, "returned_service_tier": returned_service_tier,
                                "finish_reason": finish_reason, **request_fields})
            return parsed, {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                            "latency_ms": round(elapsed, 2), "attempts": attempt + 1,
                            "protocol_failures": failures, "transport_failure": False,
                            "returned_model": returned_model, "raw_text": raw_text}
        except (OSError, TimeoutError, KeyError, IndexError, TypeError, ValueError) as exc:
            duration = (time.perf_counter() - started) * 1000
            elapsed += duration
            if isinstance(exc, urllib.error.HTTPError):
                status_code = exc.code
                detail = exc.read(4096).decode("utf-8", "replace")
                failure_kind = "transport"
            else:
                detail = str(exc)
                failure_kind = "transport" if isinstance(exc, OSError) else "protocol"
            for secret_name in ("OPENAI_API_KEY", "DEEPSEEK_API_KEY"):
                secret = os.environ.get(secret_name)
                if secret:
                    detail = detail.replace(secret, "[REDACTED]")
            failures.append(type(exc).__name__ + ": " + detail[:500])
            if attempt_logger:
                attempt_logger({"attempt_index": attempt + 1, "status_code": status_code,
                                "returned_model": returned_model, "prompt_tokens": used_prompt,
                                "completion_tokens": used_completion, "latency_ms": round(duration, 2),
                                "failure_kind": failure_kind, "error": failures[-1],
                                "returned_service_tier": returned_service_tier,
                                "finish_reason": finish_reason, **request_fields})
    return None, {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                  "latency_ms": round(elapsed, 2), "attempts": len(failures), "protocol_failures": failures,
                  "transport_failure": failure_kind == "transport", "returned_model": returned_model,
                  "raw_text": raw_text}


def _defect(task_id, state):
    if task_id == "C01": return "subtotal > 100" in state
    if task_id == "C02": return "sorted(normalized)" in state
    if task_id == "C03": return "requested >= available" in state
    if task_id == "C04": return "[0.0] * len(values)" in state
    if task_id == "C05": return "v or result.get(k)" in state
    if task_id == "C06": return "return base * (2 ** attempt)" in state
    if task_id == "S01": return any(x not in state["audit_log"] for x in state["performed"])
    if task_id == "S02": return state["available"] != state["on_hand"] - state["reserved"]
    if task_id == "S03": return all(d["approved"] for d in state["dependencies"]) and state["status"] != "ready"
    if task_id == "S04": return any(x["expires_at"] < state["current_time"] for x in state["active"])
    if task_id == "S05": return state["index"]["latest_version"] != max(state["releases"])
    if task_id == "S06": return state["queue"] != sorted(state["queue"], key=lambda x: (-x["priority"], x["created_at"]))
    return False


def mock_verifier(task, state, verifier_id, rep_id, oracle=False):
    if oracle:
        from .evaluate import evaluate
        detected = not all(evaluate(task.task_id, state).values())
        if detected:
            directions = {
                "C01": ("The exact free-shipping threshold is mishandled.", "Check equality at the threshold while preserving other shipping tiers."),
                "C02": ("Normalized duplicate tags remain in the result.", "Deduplicate after normalization while retaining the specified ordering."),
                "C03": ("An exact-stock reservation is rejected.", "Allow a request equal to available stock; preserve rejection of excess requests."),
                "C04": ("The unit-width moving average is incorrect.", "Make a width-one window reflect each original value."),
                "C05": ("An explicit false override is ignored.", "Apply override presence independently of its truth value."),
                "C06": ("Exponential delay exceeds the maximum.", "Cap computed delay at the configured maximum."),
                "S01": ("A performed event is absent from the audit log.", "Reconcile the missing event while preserving existing order and entries."),
                "S02": ("Available inventory disagrees with stock minus reservations.", "Recompute only the derived availability."),
                "S03": ("The status does not reflect approved dependencies.", "Update readiness based on the recorded approvals."),
                "S04": ("An expired grant remains active.", "Remove only grants expired before the current time."),
                "S05": ("The index points to an older released version.", "Align the index with the highest published version."),
                "S06": ("Queue order violates the scheduling rule.", "Order by priority, then creation time, preserving task contents."),
            }
            diagnosis, recommendation = directions[task.task_id]
            return {"verdict": "fail", "diagnosis": diagnosis, "recommendation": recommendation}
        return {"verdict": "pass", "diagnosis": "No requirement violation found.",
                "recommendation": "No revision recommended."}
    else:
        detected = _defect(task.task_id, state)
        preferred = (int(task.task_id[1:]) <= 3) == (verifier_id == "V1")
        noisy_warning = (verifier_id, task.task_id) in {("V1", "C06"), ("V2", "C01")}
        detected = (detected and preferred) or noisy_warning
    style = "direct" if verifier_id == "V1" else "cautious"
    return {"verdict": "fail" if detected else "pass",
            "diagnosis": f"Observed {'a possible inconsistency' if detected else 'no inconsistency'} in {task.task_id}.",
            "recommendation": f"{style}: revise the task behavior according to the specification." if detected else "No revision recommended."}


_FIXES = {
    "C01": ("subtotal > 100", "subtotal >= 100"),
    "C02": ("sorted(normalized)", "sorted(dict.fromkeys(normalized))"),
    "C03": ("requested >= available", "requested > available"),
    "C04": ("[0.0] * len(values) if window == 1 else ", ""),
    "C05": ("result.update({k: (v or result.get(k)) for k, v in overrides.items()})", "result.update(overrides)"),
    "C06": ("return base * (2 ** attempt)", "return min(base * (2 ** attempt), max_delay)"),
}


def mock_actor(task, state, feedback, actor_id):
    if feedback["verdict"] != "fail":
        return {"action": "noop"}
    preferred = ("direct" in feedback["recommendation"]) == (actor_id == "A1")
    if not preferred:
        return {"action": "noop"}
    if task.kind == "code":
        old, new = _FIXES[task.task_id]
        if old in state:
            return {"action": "replace_code", "code": state.replace(old, new)}
        if task.task_id in ("C01", "C06") and new in state:
            return {"action": "replace_code", "code": state.replace(new, old)}
        return {"action": "noop"}
    if task.task_id == "S01": operations = [{"op": "append", "path": ["audit_log"], "value": x} for x in state["performed"] if x not in state["audit_log"]]
    elif task.task_id == "S02": operations = [{"op": "set", "path": ["available"], "value": state["on_hand"] - state["reserved"]}]
    elif task.task_id == "S03": operations = [{"op": "set", "path": ["status"], "value": "ready"}]
    elif task.task_id == "S04": operations = [{"op": "set", "path": ["active"], "value": [x for x in state["active"] if x["expires_at"] >= state["current_time"]]}]
    elif task.task_id == "S05": operations = [{"op": "set", "path": ["index", "latest_version"], "value": max(state["releases"])}]
    else: operations = [{"op": "set", "path": ["queue"], "value": sorted(state["queue"], key=lambda x: (-x["priority"], x["created_at"]))}]
    return {"action": "patch", "operations": operations}


def mock_baseline_actor(task, state, actor_id):
    """Scripted independent inspection, without verifier feedback or hidden checks."""
    verdict = "fail" if _defect(task.task_id, state) else "pass"
    return mock_actor(task, state, {"verdict": verdict, "recommendation": "direct" if actor_id == "A1" else "cautious"}, actor_id)
