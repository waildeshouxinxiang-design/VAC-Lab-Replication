"""Apply exactly one actor action to a deep copied branch."""

from copy import deepcopy


def apply_action(state, action, kind):
    branch = deepcopy(state)
    name = action["action"]
    if name == "noop":
        return branch
    if name == "replace_code":
        if kind != "code" or not isinstance(action.get("code"), str):
            raise ValueError("invalid replace_code")
        compile(action["code"], "<actor-code>", "exec")
        return action["code"]
    if name != "patch" or kind != "state":
        raise ValueError("invalid action for task kind")
    for operation in action["operations"]:
        path = operation["path"]
        if not isinstance(path, list) or not path:
            raise ValueError("path must be nonempty list")
        node = branch
        for key in path[:-1]:
            node = node[key]
        key = path[-1]
        if operation["op"] == "set":
            node[key] = deepcopy(operation["value"])
        elif operation["op"] == "remove":
            if isinstance(node, list):
                del node[key]
            else:
                del node[key]
        elif operation["op"] == "append":
            node[key].append(deepcopy(operation["value"]))
        else:
            raise ValueError("unknown patch op")
    return branch
