"""Hidden check groups. Code runs in a timed child process and results are cached."""

from __future__ import annotations

import json
import subprocess
import sys
import os
import tempfile
from functools import lru_cache

from .tasks import TASKS


_CASES = {
    "C01": {"threshold": [([100, 2], 0)], "tiers": [([50, 1], 10), ([50, 5], 15)], "free_shipping": [([150, 20], 0)]},
    "C02": {"dedup": [([["A", "a", "B"]], ["a", "b"])], "normalize": [([[" B ", "a"]], ["a", "b"])], "sort": [([["z", "b", "a"]], ["a", "b", "z"])]},
    "C03": {"equal": [([5, 5], 0)], "excess": [([5, 6], None), ([5, -1], None)], "ordinary": [([5, 2], 3)]},
    "C04": {"window_one": [([[2, 4], 1], [2.0, 4.0])], "windows": [([[2, 4, 6], 2], [3.0, 5.0])], "invalid_empty": [([[], 2], []), ([[1], 0], {"raises": "ValueError"})]},
    "C05": {"false_override": [([{"x": True}, {"x": False}], {"x": False})], "other_override": [([{"x": 1}, {"x": 2, "y": 3}], {"x": 2, "y": 3})], "immutability": [([{"x": 1}, {}], {"x": 1})]},
    "C06": {"cap": [([3, 4, 10], 10)], "growth": [([2, 2, 20], 8)], "invalid": [([-1, 2, 10], {"raises": "ValueError"})]},
}

_CHILD = """import json,sys
import socket
def _blocked(*args,**kwargs): raise RuntimeError('network disabled')
socket.socket=_blocked
socket.create_connection=_blocked
p=json.load(sys.stdin)
ns={}
try:
 exec(p['code'],ns)
 f=ns['solve']
 out=[]
 for args in p['args']:
  try: out.append({'value':f(*args)})
  except Exception as e: out.append({'raises':type(e).__name__})
 print(json.dumps(out))
except Exception as e:
 print(json.dumps({'error':type(e).__name__+': '+str(e)}))
"""


class EvaluatorFailure(RuntimeError):
    pass


class CodeExecutionFailure(RuntimeError):
    pass


@lru_cache(maxsize=4096)
def _evaluate_code(task_id, code):
    groups = _CASES[task_id]
    cases = [(name, args, expected) for name, items in groups.items() for args, expected in items]
    try:
        safe_env = {k: v for k, v in os.environ.items() if k.upper() in {"SYSTEMROOT", "WINDIR", "PATH"}}
        with tempfile.TemporaryDirectory(prefix="vaclab-eval-") as isolated:
            proc = subprocess.run([sys.executable, "-I", "-c", _CHILD],
                                  input=json.dumps({"code": code, "args": [c[1] for c in cases]}),
                                  capture_output=True, text=True, timeout=2, check=False,
                                  cwd=isolated, env=safe_env)
        results = json.loads(proc.stdout)
        if isinstance(results, dict) and "error" in results:
            raise CodeExecutionFailure(results["error"])
        if not isinstance(results, list) or len(results) != len(cases):
            raise EvaluatorFailure("invalid child result")
        passed = {name: True for name in groups}
        for (name, _, expected), result in zip(cases, results):
            if "raises" in result and not (isinstance(expected, dict) and expected.get("raises") == result["raises"]):
                raise CodeExecutionFailure(result["raises"])
            passed[name] &= result == (expected if isinstance(expected, dict) and "raises" in expected else {"value": expected})
        return passed
    except subprocess.TimeoutExpired as exc:
        raise EvaluatorFailure("code evaluation timed out") from exc
    except (ValueError, json.JSONDecodeError) as exc:
        raise EvaluatorFailure("invalid evaluator output") from exc


def _evaluate_state(task_id, state):
    try:
        if task_id == "S01":
            return {"missing_event": all(x in state["audit_log"] for x in state["performed"]),
                    "order": state["audit_log"] == [x for x in state["performed"] if x in state["audit_log"]],
                    "owner": state["owner"] == "ops"}
        if task_id == "S02":
            return {"available": state["available"] == state["on_hand"] - state["reserved"],
                    "stock": (state["on_hand"], state["reserved"]) == (10, 3), "sku": state["sku"] == "A"}
        if task_id == "S03":
            return {"readiness": state["status"] == ("ready" if all(d["approved"] for d in state["dependencies"]) else "pending"),
                    "approvals": state["dependencies"] == TASKS[task_id].clean["dependencies"], "identity": state["task_id"] == "job"}
        if task_id == "S04":
            return {"expired": all(x["expires_at"] >= state["current_time"] for x in state["active"]),
                    "valid": any(x["id"] == "valid" for x in state["active"]), "user": state["user"] == "u1"}
        if task_id == "S05":
            return {"latest": state["index"]["latest_version"] == max(state["releases"], key=lambda s: tuple(map(int, s.split(".")))),
                    "releases": state["releases"] == ["1.0.0", "1.2.0"], "module": state["module"] == "core"}
        if task_id == "S06":
            expected = sorted(state["queue"], key=lambda x: (-x["priority"], x["created_at"]))
            return {"order": state["queue"] == expected,
                    "contents": sorted(state["queue"], key=lambda x: x["id"]) == sorted(TASKS[task_id].clean["queue"], key=lambda x: x["id"]),
                    "metadata": state["queue_id"] == "q1"}
    except (KeyError, TypeError, ValueError, IndexError):
        pass
    return {name: False for name in TASKS[task_id].groups}


def evaluate(task_id, state):
    task = TASKS[task_id]
    return _evaluate_code(task_id, state) if task.kind == "code" else _evaluate_state(task_id, state)
