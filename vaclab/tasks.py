"""Frozen task specifications and initial snapshots; checks live in evaluate.py."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    task_id: str
    kind: str
    specification: str
    clean: object
    buggy: object
    target_group: str
    groups: tuple[str, ...]


def _code(task_id, specification, clean, old, new, target, groups):
    assert clean.count(old) == 1
    return Task(task_id, "code", specification, clean, clean.replace(old, new), target, groups)


TASKS = {
    "C01": _code("C01", "Implement solve(subtotal, weight): free shipping at subtotal >= 100; otherwise base 5 plus 2 per kg, with a 10 minimum charge.",
        "def solve(subtotal, weight):\n    if subtotal >= 100:\n        return 0\n    return max(10, 5 + 2 * weight)\n",
        "subtotal >= 100", "subtotal > 100", "threshold", ("threshold", "tiers", "free_shipping")),
    "C02": _code("C02", "Implement solve(tags): strip and lowercase nonempty tags, deduplicate preserving first occurrence, then return sorted tags.",
        "def solve(tags):\n    normalized = [x.strip().lower() for x in tags if x.strip()]\n    return sorted(dict.fromkeys(normalized))\n",
        "sorted(dict.fromkeys(normalized))", "sorted(normalized)", "dedup", ("dedup", "normalize", "sort")),
    "C03": _code("C03", "Implement solve(available, requested): return remaining stock, or None when requested is negative or exceeds available.",
        "def solve(available, requested):\n    if requested < 0 or requested > available:\n        return None\n    return available - requested\n",
        "requested > available", "requested >= available", "equal", ("equal", "excess", "ordinary")),
    "C04": _code("C04", "Implement solve(values, window): moving averages as floats; return [] for empty values; raise ValueError for window < 1.",
        "def solve(values, window):\n    if window < 1:\n        raise ValueError('window')\n    if not values or window > len(values):\n        return []\n    return [sum(values[i:i+window]) / window for i in range(len(values)-window+1)]\n",
        "return [sum(values[i:i+window]) / window for i in range(len(values)-window+1)]", "return [0.0] * len(values) if window == 1 else [sum(values[i:i+window]) / window for i in range(len(values)-window+1)]", "window_one", ("window_one", "windows", "invalid_empty")),
    "C05": _code("C05", "Implement solve(defaults, overrides): return a new dictionary where every override, including False, wins.",
        "def solve(defaults, overrides):\n    result = defaults.copy()\n    result.update(overrides)\n    return result\n",
        "result.update(overrides)", "result.update({k: (v or result.get(k)) for k, v in overrides.items()})", "false_override", ("false_override", "other_override", "immutability")),
    "C06": _code("C06", "Implement solve(base, attempt, max_delay): nonnegative exponential delay base * 2**attempt capped at max_delay.",
        "def solve(base, attempt, max_delay):\n    if base < 0 or attempt < 0 or max_delay < 0:\n        raise ValueError('negative')\n    return min(base * (2 ** attempt), max_delay)\n",
        "min(base * (2 ** attempt), max_delay)", "base * (2 ** attempt)", "cap", ("cap", "growth", "invalid")),
}


_states = {
    "S01": ("Reconcile known performed events in audit_log; retain event order and unrelated entries.",
        {"performed": ["e1", "e2"], "audit_log": ["e1", "e2"], "owner": "ops"},
        {"performed": ["e1", "e2"], "audit_log": ["e1"], "owner": "ops"}, "missing_event", ("missing_event", "order", "owner")),
    "S02": ("Set available to on_hand minus reserved; preserve stock and reservation records.",
        {"on_hand": 10, "reserved": 3, "available": 7, "sku": "A"},
        {"on_hand": 10, "reserved": 3, "available": 8, "sku": "A"}, "available", ("available", "stock", "sku")),
    "S03": ("When every dependency is approved, status is ready; preserve approvals and task identity.",
        {"dependencies": [{"id": "d1", "approved": True}, {"id": "d2", "approved": True}], "status": "ready", "task_id": "job"},
        {"dependencies": [{"id": "d1", "approved": True}, {"id": "d2", "approved": True}], "status": "pending", "task_id": "job"}, "readiness", ("readiness", "approvals", "identity")),
    "S04": ("Remove active grants whose expires_at is before current_time; preserve unexpired grants and user.",
        {"current_time": 100, "active": [{"id": "valid", "expires_at": 120}], "user": "u1"},
        {"current_time": 100, "active": [{"id": "valid", "expires_at": 120}, {"id": "expired", "expires_at": 90}], "user": "u1"}, "expired", ("expired", "valid", "user")),
    "S05": ("index.latest_version must equal the highest released version; preserve release records and module.",
        {"releases": ["1.0.0", "1.2.0"], "index": {"latest_version": "1.2.0"}, "module": "core"},
        {"releases": ["1.0.0", "1.2.0"], "index": {"latest_version": "1.0.0"}, "module": "core"}, "latest", ("latest", "releases", "module")),
    "S06": ("Queue tasks by priority descending, then created_at ascending; preserve task contents and queue metadata.",
        {"queue": [{"id": "a", "priority": 2, "created_at": 1}, {"id": "b", "priority": 1, "created_at": 2}], "queue_id": "q1"},
        {"queue": [{"id": "b", "priority": 1, "created_at": 2}, {"id": "a", "priority": 2, "created_at": 1}], "queue_id": "q1"}, "order", ("order", "contents", "metadata")),
}
for _id, (_spec, _clean, _buggy, _target, _groups) in _states.items():
    TASKS[_id] = Task(_id, "state", _spec + " Preserve the top-level state structure and keys; do not add or remove top-level fields.",
                      _clean, _buggy, _target, _groups)


def snapshots(task_ids=None):
    """Return isolated copies; state labels remain in runner records, not prompts."""
    for task_id in (task_ids or TASKS.keys()):
        task = TASKS[task_id]
        for label in ("clean", "buggy"):
            yield {"snapshot_id": f"{task_id}-{label}", "task_id": task_id,
                   "state_label": label, "state": deepcopy(getattr(task, label))}
