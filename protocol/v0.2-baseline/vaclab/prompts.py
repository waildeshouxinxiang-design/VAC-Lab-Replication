"""Only public specification and current state enter model prompts."""

import json


def verifier_messages(task, state):
    return [{"role": "system", "content": "Judge only the public task and current snapshot. Return JSON only, exactly {\"verdict\":\"pass|fail\",\"diagnosis\":\"...\",\"recommendation\":\"...\"}. No hidden checks are available."},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state}, ensure_ascii=False)}]


def actor_messages(task, state, feedback):
    return [{"role": "system", "content": "Make one independent decision. Accept or reject verifier feedback. Return one JSON object only, with no explanation or extra keys. For a state task choose exactly {\"action\":\"noop\"} or {\"action\":\"patch\",\"operations\":[{\"op\":\"set\",\"path\":[\"status\"],\"value\":\"ready\"}]}. Each operation needs a path array, and set/append need value. For a code task choose exactly {\"action\":\"noop\"} or {\"action\":\"replace_code\",\"code\":\"complete Python source\"}."},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state,
                                                      "verifier_feedback": feedback}, ensure_ascii=False)}]


def baseline_actor_messages(task, state):
    """B0 has no diagnosis or external feedback in its prompt."""
    return [{"role": "system", "content": "Independently inspect the public task and current snapshot. Decide whether to revise it in one step. Return one JSON object only, with no explanation or extra keys. For state tasks use exactly {\"action\":\"noop\"} or {\"action\":\"patch\",\"operations\":[{\"op\":\"set\",\"path\":[\"status\"],\"value\":\"ready\"}]}. For code tasks use exactly {\"action\":\"noop\"} or {\"action\":\"replace_code\",\"code\":\"complete Python source\"}."},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state}, ensure_ascii=False)}]
