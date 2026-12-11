"""P5 hidden group evaluator; executes code in the existing native sandbox."""
from __future__ import annotations

import json
import subprocess
import tempfile
from functools import lru_cache

from .evaluate import CodeExecutionFailure, EvaluatorFailure, _run_confined, structural_audit
from .p5_tasks import TASKS


@lru_cache(maxsize=4096)
def _code(task_id, source):
    groups = TASKS[task_id].cases
    cases = [(name, args, expected) for name, items in groups.items()
             for args, expected in items]
    try:
        with tempfile.TemporaryDirectory(prefix="vaclab-p5-eval-") as isolated:
            code, stdout, stderr = _run_confined(
                {"code": source, "args": [args for _, args, _ in cases]}, isolated)
        if code != 0:
            raise EvaluatorFailure("sandbox child exited: " + stderr[:200])
        results = json.loads(stdout)
        if isinstance(results, dict):
            raise CodeExecutionFailure(results.get("error", "invalid result"))
        if not isinstance(results, list) or len(results) != len(cases):
            raise EvaluatorFailure("invalid sandbox result count")
        passed = dict.fromkeys(groups, True)
        for (name, _, expected), result in zip(cases, results):
            if "raises" in result and not (isinstance(expected, dict) and expected.get("raises") == result["raises"]):
                raise CodeExecutionFailure(result["raises"])
            passed[name] &= result == (expected if isinstance(expected, dict) and "raises" in expected else {"value": expected})
        return passed
    except subprocess.TimeoutExpired as exc:
        raise EvaluatorFailure("code evaluation timed out") from exc
    except (ValueError, json.JSONDecodeError) as exc:
        raise EvaluatorFailure("invalid sandbox output") from exc


def evaluate(task_id, state):
    task = TASKS[task_id]
    if task.kind == "code":
        return _code(task_id, state)
    try:
        return {name: bool(check(state)) for name, check in task.cases.items()}
    except (AttributeError, KeyError, IndexError, TypeError, ValueError):
        return dict.fromkeys(task.groups, False)


__all__ = ["evaluate", "structural_audit", "EvaluatorFailure", "CodeExecutionFailure"]
