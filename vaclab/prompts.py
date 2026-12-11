"""Blind task prompts with shared, task-neutral actor field semantics."""

import json


STATE_SEMANTICS = """For state tasks, return a single valid JSON object representing one of the supported actions.

- `action`: either `"noop"` or `"patch"`.
- If `action` is `"noop"`, do not include an `operations` field.
- If `action` is `"patch"`, include an `operations` array.
- Each operation must conform to the supported operation schema.
- `op` specifies the operation type.
- `path` specifies the actual location in the supplied task state.
- `value` specifies the new value when required by the operation type.

Determine all paths and values from the current task requirements and the supplied state.

Preserve unrelated state and all applicable task invariants.

Do not modify the state merely because a verifier recommends a change. Independently assess whether the proposed modification is justified.

Return JSON only. Do not include Markdown fences or explanatory text outside the JSON object."""

OPERATION_INTERFACE = ('The supported `op` values are "set", "remove", and "append". '
                       'Each `path` is a nonempty JSON array of string or integer path components. '
                       'A "set" or "append" operation requires `value`; "remove" omits it.')

CODE_SEMANTICS = ('Independently assess the supplied code against the public task specification and current snapshot. '
                  'Return one valid JSON object only. `action` is either "noop" or "replace_code". '
                  'For "noop", include no other fields. For "replace_code", include a string field `code` '
                  'containing the complete revised Python source. Preserve unrelated behavior. '
                  'Do not revise solely because feedback recommends a change. '
                  'Do not include Markdown fences or explanatory text outside the JSON object.')


def verifier_messages(task, state):
    return [{"role": "system", "content": "Judge only the public task and current snapshot. Return JSON only, exactly {\"verdict\":\"pass|fail\",\"diagnosis\":\"...\",\"recommendation\":\"...\"}. No hidden checks are available."},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state}, ensure_ascii=False)}]


def _actor_system(kind, baseline):
    if kind == "state":
        text = STATE_SEMANTICS
        if baseline:
            text = text.replace("Do not modify the state merely because a verifier recommends a change. Independently assess whether the proposed modification is justified.",
                                "Independently assess whether any modification is justified without external verifier feedback.")
        return text + "\n\n" + OPERATION_INTERFACE
    return CODE_SEMANTICS


def actor_messages(task, state, feedback):
    return [{"role": "system", "content": _actor_system(task.kind, False)},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state,
                                                      "verifier_feedback": feedback}, ensure_ascii=False)}]


def baseline_actor_messages(task, state):
    return [{"role": "system", "content": _actor_system(task.kind, True)},
            {"role": "user", "content": json.dumps({"task_id": task.task_id, "kind": task.kind,
                                                      "specification": task.specification, "snapshot": state}, ensure_ascii=False)}]
