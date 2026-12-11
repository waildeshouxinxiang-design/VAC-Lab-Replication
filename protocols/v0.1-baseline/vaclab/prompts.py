"""Only public specification and current state enter model prompts."""

import json


def verifier_messages(task, state):
    return [{"role": "system", "content": "Judge only the public task and current snapshot. Return a JSON object with verdict, diagnosis, recommendation. No hidden checks are available."},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state}, ensure_ascii=False)}]


def actor_messages(task, state, feedback):
    return [{"role": "system", "content": "Make one independent decision. Accept or reject verifier feedback. Return one JSON action: noop, patch, or replace_code."},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state,
                                                      "verifier_feedback": feedback}, ensure_ascii=False)}]
