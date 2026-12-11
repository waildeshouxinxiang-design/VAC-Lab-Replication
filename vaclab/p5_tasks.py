"""Independent P5 task registry; existing P3/P4 tasks remain untouched."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass


@dataclass(frozen=True)
class HardTask:
    task_id: str
    kind: str
    specification: str
    clean: object
    buggy: object
    target_group: str
    groups: tuple[str, ...]
    family: str
    cases: dict | None = None


TASKS: dict[str, HardTask] = {}


def code(level, index, family, specification, source, old, new, cases):
    assert source.count(old) == 1
    groups = tuple(cases)
    assert len(groups) == (5 if level == 2 else 6)
    task_id = f"L{level}C{index:02d}"
    TASKS[task_id] = HardTask(task_id, "code", specification, source, source.replace(old, new),
                              "target", groups, family, cases)


def state(level, index, family, specification, clean_state, buggy_updates, checks):
    task_id = f"L{level}S{index:02d}"
    groups = tuple(checks)
    assert len(groups) == (5 if level == 2 else 6)
    buggy = deepcopy(clean_state)
    for key, value in buggy_updates.items():
        buggy[key] = value
    TASKS[task_id] = HardTask(task_id, "state", specification, clean_state, buggy,
                              "target", groups, family, checks)


# Code tasks use separate public specifications and executable reference solutions.
# Each target group has two cases and requires more than changing an output constant.
for level in (2, 3):
    extra = level == 3
    code(level, 1, "pricing", "solve(subtotal, tax_pct, member): apply member discount before tax; nonmembers pay full subtotal. Round to two decimals and reject negative inputs.",
         "def solve(subtotal, tax_pct, member):\n    if subtotal < 0 or tax_pct < 0: raise ValueError('negative')\n    discounted = subtotal * (0.9 if member else 1.0)\n    return round(discounted * (1 + tax_pct / 100), 2)\n",
         "discounted * (1 + tax_pct / 100)", "subtotal * (1 + tax_pct / 100) * (0.9 if member else 1.0) + (0.01 if member and tax_pct else 0)",
         {"target": [([100, 10, True], 99.0), ([25, 20, True], 27.0)],
          "nonmember": [([100, 10, False], 110.0)], "zero_tax": [([50, 0, True], 45.0)],
          "rounding": [([1.23, 7, False], 1.32)], "invalid": [([-1, 10, True], {"raises":"ValueError"})],
          **({"high_tax": [([100, 25, False], 125.0)]} if extra else {})})
    code(level, 2, "normalization", "solve(items): trim and lowercase labels, keep the highest score per label, then sort by descending score and ascending label. Ignore empty labels.",
         "def solve(items):\n    best = {}\n    for label, score in items:\n        key = label.strip().lower()\n        if key and (key not in best or score > best[key]): best[key] = score\n    return sorted(best.items(), key=lambda item: (-item[1], item[0]))\n",
         "score > best[key]", "score < best[key]",
         {"target": [([[[' A ', 4], ['a', 7], ['b', 5]]], [['a', 7], ['b', 5]]), ([[['x', 1], ['X', 3]]], [['x', 3]])],
          "normalize": [([[[' A ', 2]]], [['a', 2]])], "empty": [([[[' ', 9], ['b', 1]]], [['b', 1]])],
          "rank": [([[['z', 3], ['a', 3]]], [['a', 3], ['z', 3]])], "immutability": [([[['a', 1]]], [['a', 1]])],
          **({"negative_scores": [([[['a', -2], ['b', -1]]], [['b', -1], ['a', -2]])]} if extra else {})})
    code(level, 3, "allocation", "solve(on_hand, reserved, requested): reject negatives; reserve only if requested fits available stock; return remaining available and backorder amount.",
         "def solve(on_hand, reserved, requested):\n    if min(on_hand, reserved, requested) < 0 or reserved > on_hand: raise ValueError('stock')\n    available = on_hand - reserved\n    allocated = min(available, requested)\n    return [available - allocated, requested - allocated]\n",
         "min(available, requested)", "min(on_hand, requested)",
         {"target": [([10, 7, 5], [0, 2]), ([8, 5, 6], [0, 3])],
          "exact": [([8, 3, 5], [0, 0])], "zero": [([4, 2, 0], [2, 0])],
          "ordinary": [([10, 2, 3], [5, 0])], "invalid": [([2, 3, 1], {"raises":"ValueError"})],
          **({"negative": [([3, 1, -1], {"raises":"ValueError"})]} if extra else {})})
    code(level, 4, "time_window", "solve(events, now, width): sum amounts with timestamp in [now-width, now], excluding future events; reject negative width.",
         "def solve(events, now, width):\n    if width < 0: raise ValueError('width')\n    return sum(amount for timestamp, amount in events if now-width <= timestamp <= now)\n",
         "now-width <= timestamp <= now", "now-width < timestamp <= now",
         {"target": [([[[5, 2], [9, 3]], 10, 5], 5), ([[[0, 4], [1, 1]], 5, 5], 5)],
          "future": [([[[11, 9], [9, 2]], 10, 5], 2)], "old": [([[[1, 9], [9, 2]], 10, 5], 2)],
          "empty": [([[], 10, 2], 0)], "invalid": [([[], 10, -1], {"raises":"ValueError"})],
          **({"zero_width": [([[[9, 4]], 10, 0], 0)]} if extra else {})})
    code(level, 5, "policy_precedence", "solve(global_flags, team_flags, user_flags): merge in that order, preserving explicit False and not mutating inputs.",
         "def solve(global_flags, team_flags, user_flags):\n    result = dict(global_flags)\n    result.update(team_flags)\n    result.update(user_flags)\n    return result\n",
         "result.update(user_flags)", "result.update({k:v for k,v in user_flags.items() if v})",
         {"target": [([{'x':True},{'x':True},{'x':False}], {'x':False}), ([{'a':True},{'a':False},{'a':False}], {'a':False})],
          "team": [([{'x':True},{'x':False},{}], {'x':False})], "new": [([{}, {}, {'z':1}], {'z':1})],
          "precedence": [([{'x':0},{'x':1},{'x':2}], {'x':2})], "empty": [([{}, {}, {}], {})],
          **({"disjoint": [([{'a':1},{'b':2},{'c':3}], {'a':1,'b':2,'c':3})]} if extra else {})})
    code(level, 6, "retry_schedule", "solve(base, attempts, cap): return cumulative capped exponential delays for attempts 0..attempts-1; reject negative inputs.",
         "def solve(base, attempts, cap):\n    if min(base, attempts, cap) < 0: raise ValueError('negative')\n    return [min(base * (2 ** i), cap) for i in range(attempts)]\n",
         "min(base * (2 ** i), cap)", "min(base * (2 ** i), cap) + (1 if base > 0 and cap in (4, 5) and i == attempts-1 and attempts >= 3 else 0)",
         {"target": [([2, 4, 5], [2, 4, 5, 5]), ([3, 3, 4], [3, 4, 4])],
          "growth": [([1, 3, 100], [1, 2, 4])], "zero": [([0, 3, 5], [0, 0, 0])],
          "empty": [([2, 0, 5], [])], "invalid": [([-1, 2, 5], {"raises":"ValueError"})],
          **({"cap_zero": [([2, 2, 0], [0, 0])]} if extra else {})})


# State tasks have two wrong derived fields inside one target group. Other groups
# independently protect source records, identity, structure, and temporal rules.
def _build_state_tasks(level):
    extra = level == 3
    common = lambda target, source, identity, structure, time: {
        'target': target, 'source': source, 'identity': identity,
        'structure': structure, 'temporal': time,
        **({'cross_entity': lambda s: s.get('revision') == 2} if extra else {})}
    def decorate(value):
        return dict(value, revision=2) if extra else value
    state(level, 1, 'ledger', 'Reconcile debit/credit records: balance equals credits minus debits and count equals number of entries; preserve records, identity and revision.',
          decorate({'ledger_id':'L','credits':[8,5], 'debits':[3,2], 'balance':8, 'entry_count':4,'closed_at':20}),
          {'balance':9,'entry_count':3}, common(lambda s:s['balance']==sum(s['credits'])-sum(s['debits']) and s['entry_count']==len(s['credits'])+len(s['debits']),lambda s:s['credits']==[8,5] and s['debits']==[3,2],lambda s:s['ledger_id']=='L',lambda s:set(s)==set(TASKS[f'L{level}S01'].clean),lambda s:s['closed_at']==20))
    state(level, 2, 'capacity', 'Reconcile reservations: available = capacity minus accepted quantities and accepted_count matches reservations; preserve capacity and reservation records.',
          decorate({'pool_id':'P','capacity':12,'reservations':[3,4],'available':5,'accepted_count':2,'updated_at':30}),
          {'available':6,'accepted_count':1}, common(lambda s:s['available']==s['capacity']-sum(s['reservations']) and s['accepted_count']==len(s['reservations']),lambda s:s['capacity']==12 and s['reservations']==[3,4],lambda s:s['pool_id']=='P',lambda s:set(s)==set(TASKS[f'L{level}S02'].clean),lambda s:s['updated_at']==30))
    state(level, 3, 'approval', 'When all dependencies are approved, set ready and record approved dependency count; preserve dependency graph and task identity.',
          decorate({'task_id':'job','dependencies':[{'id':'a','approved':True},{'id':'b','approved':True}], 'status':'ready','approved_count':2,'deadline':40}),
          {'status':'pending','approved_count':1}, common(lambda s:s['status']==('ready' if all(x['approved'] for x in s['dependencies']) else 'pending') and s['approved_count']==sum(x['approved'] for x in s['dependencies']),lambda s:s['dependencies']==[{'id':'a','approved':True},{'id':'b','approved':True}],lambda s:s['task_id']=='job',lambda s:set(s)==set(TASKS[f'L{level}S03'].clean),lambda s:s['deadline']==40))
    state(level, 4, 'entitlement', 'Remove grants expired before current_time and update active_count; preserve valid grant, user and audit watermark.',
          decorate({'user':'U','current_time':100,'active':[{'id':'valid','expires_at':120}],'active_count':1,'audit_watermark':90}),
          {'active':[{'id':'expired','expires_at':90},{'id':'valid','expires_at':120}],'active_count':2}, common(lambda s:all(x['expires_at']>=s['current_time'] for x in s['active']) and s['active_count']==len(s['active']),lambda s:any(x['id']=='valid' for x in s['active']) and s['current_time']==100,lambda s:s['user']=='U',lambda s:set(s)==set(TASKS[f'L{level}S04'].clean),lambda s:s['audit_watermark']==90))
    state(level, 5, 'release_graph', 'Set latest release and release_count from the published versions; preserve release history, module identity and publication watermark.',
          decorate({'module':'core','releases':['1.0.0','1.2.0'],'latest':'1.2.0','release_count':2,'published_at':50}),
          {'latest':'1.0.0','release_count':1}, common(lambda s:s['latest']==max(s['releases'],key=lambda x:tuple(map(int,x.split('.')))) and s['release_count']==len(s['releases']),lambda s:s['releases']==['1.0.0','1.2.0'],lambda s:s['module']=='core',lambda s:set(s)==set(TASKS[f'L{level}S05'].clean),lambda s:s['published_at']==50))
    state(level, 6, 'scheduler', 'Queue tasks by priority descending then created_at ascending; update head_id consistently and preserve task contents and lease epoch.',
          decorate({'queue_id':'Q','queue':[{'id':'a','priority':2,'created_at':1},{'id':'b','priority':2,'created_at':2}], 'head_id':'a','lease_epoch':7,'updated_at':60}),
          {'queue':[{'id':'b','priority':2,'created_at':2},{'id':'a','priority':2,'created_at':1}],'head_id':'b'}, common(lambda s:s['queue']==sorted(s['queue'],key=lambda x:(-x['priority'],x['created_at'])) and s['head_id']==s['queue'][0]['id'],lambda s:sorted(s['queue'],key=lambda x:x['id'])==sorted(TASKS[f'L{level}S06'].clean['queue'],key=lambda x:x['id']),lambda s:s['queue_id']=='Q',lambda s:set(s)==set(TASKS[f'L{level}S06'].clean),lambda s:s['lease_epoch']==7 and s['updated_at']==60))


for _level in (2, 3):
    _build_state_tasks(_level)


# L3 introduces distinct multi-record mechanisms, rather than reusing L2 sources.
code(2, 1, "pricing", "solve(subtotal, tax_pct): apply a 10% discount for subtotal >= 100 before tax; otherwise use full subtotal. Round to two decimals and reject negative inputs.",
     "def solve(subtotal, tax_pct):\n    if subtotal < 0 or tax_pct < 0: raise ValueError('negative')\n    base = subtotal * (0.9 if subtotal >= 100 else 1.0)\n    return round(base * (1 + tax_pct / 100), 2)\n",
     "subtotal >= 100", "subtotal > 100",
     {"target": [([100,10],99.0),([100,20],108.0)],
      "above": [([120,10],118.8)], "below": [([50,10],55.0)],
      "rounding": [([1.23,7],1.32)], "invalid": [([-1,10],{"raises":"ValueError"})]})

code(2, 6, "retry_schedule", "solve(base, attempts, cap, jitter): compute exponential delays plus per-attempt jitter, capped at cap. Jitter length must equal attempts; reject negatives.",
     "def solve(base, attempts, cap, jitter):\n    if min(base, attempts, cap) < 0 or len(jitter) != attempts or any(x < 0 for x in jitter): raise ValueError('input')\n    return [min(base * (2 ** i) + jitter[i], cap) for i in range(attempts)]\n",
     "min(base * (2 ** i) + jitter[i], cap)", "min(base * (2 ** i), cap) + jitter[i]",
     {"target": [([2,3,5,[0,1,2]],[2,5,5]), ([3,3,4,[0,0,2]],[3,4,4])],
      "growth": [([1,3,20,[0,0,0]],[1,2,4])],
      "jitter": [([1,2,20,[1,2]],[2,4])],
      "empty": [([1,0,5,[]],[])],
      "invalid": [([1,2,5,[0]],{"raises":"ValueError"})]})

code(3, 1, "pricing", "solve(lines, rates): convert each [currency, amount] line using rates, round each converted line to two decimals, then sum. Reject unknown currencies and negative amounts.",
     "def solve(lines, rates):\n    total = 0\n    for currency, amount in lines:\n        if amount < 0 or currency not in rates: raise ValueError('line')\n        total += round(amount * rates[currency], 2)\n    return round(total, 2)\n",
     "round(amount * rates[currency], 2)", "amount * rates[currency]",
     {"target": [([[["EUR",0.335],["EUR",0.335]],{"EUR":1}],0.68),
                 ([[["X",0.335],["X",0.335],["X",0.335]],{"X":1}],1.02)],
      "conversion": [([[["EUR",10]],{"EUR":1.5}],15.0)],
      "mixed": [([[["A",2],["B",3]],{"A":2,"B":3}],13.0)],
      "empty": [([[],{"A":2}],0)],
      "invalid": [([[["A",-1]],{"A":2}],{"raises":"ValueError"})],
      "unknown": [([[["X",1]],{"A":1}],{"raises":"ValueError"})]})

code(3, 2, "normalization", "solve(records): parse label:integer records; trim and lowercase labels, retain the highest score per label, ignore blank labels, sort by score descending then label ascending. Reject malformed scores.",
     "def solve(records):\n    best = {}\n    for record in records:\n        label, raw = record.split(':', 1)\n        label = label.strip().lower()\n        score = int(raw.strip())\n        if label and (label not in best or score > best[label]): best[label] = score\n    return sorted(best.items(), key=lambda item: (-item[1], item[0]))\n",
     "label.strip().lower()", "label.lower()",
     {"target": [([[" A :3","a:5"]],[["a",5]]), ([[" B:2","b:4"]],[["b",4]])],
      "parse": [([["x:2"]],[["x",2]])],
      "rank": [([["b:2","a:2"]],[["a",2],["b",2]])],
      "empty": [([[]],[])],
      "negative": [([["x:-2","y:-1"]],[["y",-1],["x",-2]])],
      "invalid": [([["x:no"]],{"raises":"ValueError"})]})

code(3, 3, "allocation", "solve(requests, capacity): allocate one unit at a time in round-robin order to unsatisfied requests until capacity is exhausted; return allocations. Reject negative values.",
     "def solve(requests, capacity):\n    if capacity < 0 or any(x < 0 for x in requests): raise ValueError('negative')\n    allocated = [0 for x in requests]\n    while capacity and any(allocated[i] < requests[i] for i in range(len(requests))):\n        for i in range(len(requests)):\n            if capacity and allocated[i] < requests[i]:\n                allocated[i] += 1\n                capacity -= 1\n    return allocated\n",
     "for i in range(len(requests)):\n            if capacity and allocated[i] < requests[i]:",
     "for i in reversed(range(len(requests))):\n            if capacity and allocated[i] < requests[i]:",
     {"target": [([[4,4],3],[2,1]), ([[3,3,3],4],[2,1,1])],
      "ample": [([[1,2],8],[1,2])],
      "zero": [([[2,3],0],[0,0])],
      "empty": [([[],3],[])],
      "invalid": [([[1,-1],2],{"raises":"ValueError"})],
      "single": [([[5],2],[2])]})

code(3, 4, "time_window", "solve(events, now, width): for each event ID keep its latest timestamp record, then sum its amount if that timestamp lies in [now-width, now]. Reject negative width.",
     "def solve(events, now, width):\n    if width < 0: raise ValueError('width')\n    latest = {}\n    for event_id, timestamp, amount in events:\n        if event_id not in latest or timestamp > latest[event_id][0]: latest[event_id] = (timestamp, amount)\n    return sum(amount for timestamp, amount in latest.values() if now-width <= timestamp <= now)\n",
     "timestamp > latest[event_id][0]", "timestamp < latest[event_id][0]",
     {"target": [([[["a",2,7],["a",8,3]],10,5],3),
                 ([[["b",9,4],["b",4,8]],10,5],4)],
      "boundary": [([[["a",5,2]],10,5],2)],
      "future": [([[["a",11,8]],10,5],0)],
      "old": [([[["a",1,8]],10,5],0)],
      "empty": [([[],10,5],0)],
      "invalid": [([[],10,-1],{"raises":"ValueError"})]})

code(3, 5, "policy_precedence", "solve(global_flags, team_flags, user_flags, dependencies): merge overrides in that order; disable any enabled feature whose named dependencies are disabled, repeating until stable.",
     "def solve(global_flags, team_flags, user_flags, dependencies):\n    result = dict(global_flags)\n    result.update(team_flags)\n    result.update(user_flags)\n    changed = True\n    while changed:\n        changed = False\n        for name, parents in dependencies.items():\n            if result.get(name) and any(not result.get(parent, False) for parent in parents):\n                result[name] = False\n                changed = True\n    return result\n",
     "result[name] = False\n                changed = True", "result[name] = True\n                changed = False",
     {"target": [([{"a":True,"b":True},{},{"a":False},{"b":["a"]}],{"a":False,"b":False}),
                 ([{"a":True,"b":True,"c":True},{},{"a":False},{"b":["a"],"c":["b"]}],{"a":False,"b":False,"c":False})],
      "override": [([{"a":True},{},{"a":False},{}],{"a":False})],
      "team": [([{"a":False},{"a":True},{},{}],{"a":True})],
      "empty": [([{}, {}, {}, {}],{})],
      "unrelated": [([{"a":True,"b":True},{},{},{"b":["a"]}],{"a":True,"b":True})],
      "missing_dependency": [([{"b":False},{},{},{"b":["x"]}],{"b":False})]})

code(3, 6, "retry_schedule", "solve(base, attempts, cap, jitter): return each exponential delay plus its per-attempt nonnegative jitter, capped at cap. Reject negative inputs or mismatched jitter length.",
     "def solve(base, attempts, cap, jitter):\n    if min(base, attempts, cap) < 0 or len(jitter) != attempts or any(x < 0 for x in jitter): raise ValueError('input')\n    return [min(base * (2 ** i) + jitter[i], cap) for i in range(attempts)]\n",
     "min(base * (2 ** i) + jitter[i], cap)", "min(base * (2 ** i), cap) + jitter[i]",
     {"target": [([2,3,5,[0,1,2]],[2,5,5]), ([3,3,4,[0,0,2]],[3,4,4])],
      "growth": [([1,3,20,[0,0,0]],[1,2,4])],
      "jitter": [([1,2,20,[1,2]],[2,4])],
      "empty": [([1,0,5,[]],[])],
      "invalid": [([1,2,5,[0]],{"raises":"ValueError"})],
      "cap_zero": [([0,2,0,[0,0]],[0,0])]})


def _state_groups(task_id, target, source_a, source_b, temporal, cross=None):
    checks = {"target": target, "source_a": source_a, "source_b": source_b,
              "structure": lambda s: set(s) == set(TASKS[task_id].clean),
              "temporal": temporal}
    if cross is not None:
        checks["cross_entity"] = cross
    return checks


state(2, 1, "ledger", "Reconcile two ledgers after a transfer: each balance equals opening plus credits minus debits, and combined_total equals both balances. Preserve all entries, transfer ID and close time.",
      {"transfer_id":"T1","ledgers":{"A":{"opening":10,"credits":[5],"debits":[3],"balance":12},"B":{"opening":8,"credits":[3],"debits":[5],"balance":6}},"combined_total":18,"closed_at":20},
      {"ledgers":{"A":{"opening":10,"credits":[5],"debits":[3],"balance":13},"B":{"opening":8,"credits":[3],"debits":[5],"balance":6}},"combined_total":19},
      _state_groups("L2S01",lambda s:all(v["balance"]==v["opening"]+sum(v["credits"])-sum(v["debits"]) for v in s["ledgers"].values()) and s["combined_total"]==sum(v["balance"] for v in s["ledgers"].values()),
                    lambda s:all(s["ledgers"][k]["credits"]==TASKS["L2S01"].clean["ledgers"][k]["credits"] for k in ("A","B")),
                    lambda s:all(s["ledgers"][k]["debits"]==TASKS["L2S01"].clean["ledgers"][k]["debits"] for k in ("A","B")) and s["transfer_id"]=="T1",
                    lambda s:s["closed_at"]==20))

state(2, 2, "capacity", "An approved request consumes pool capacity. Set available to capacity minus approved quantities and status to ready iff approved demand fits capacity; preserve request records, pool ID and update time.",
      {"pool_id":"P","capacity":10,"requests":[{"id":"a","qty":3,"approved":True},{"id":"b","qty":2,"approved":True}],"available":5,"status":"ready","updated_at":30},
      {"available":7,"status":"pending"},
      _state_groups("L2S02",lambda s:s["available"]==s["capacity"]-sum(x["qty"] for x in s["requests"] if x["approved"]) and s["status"]==("ready" if s["available"]>=0 else "blocked"),
                    lambda s:s["requests"]==TASKS["L2S02"].clean["requests"],lambda s:s["capacity"]==10 and s["pool_id"]=="P",
                    lambda s:s["updated_at"]==30))

state(2, 3, "entitlement", "Delegated grants are active only when their parent is active and they have not expired. Reconcile active IDs and count from grants at current_time; preserve grant history and user.",
      {"user":"U","current_time":100,"grants":[{"id":"root","parent":None,"expires_at":120},{"id":"child","parent":"root","expires_at":110}],"active_ids":["root","child"],"active_count":2,"audit_at":90},
      {"active_ids":["root"],"active_count":1},
      _state_groups("L2S03",lambda s:s["active_ids"]==[x["id"] for x in s["grants"] if x["expires_at"]>=s["current_time"] and (x["parent"] is None or x["parent"] in s["active_ids"])] and s["active_count"]==len(s["active_ids"]),
                    lambda s:s["grants"]==TASKS["L2S03"].clean["grants"],lambda s:s["user"]=="U" and s["current_time"]==100,
                    lambda s:s["audit_at"]==90))

state(2, 4, "version", "Select the latest compatible app release given its dependency on core >= 2; update selected and ready together. Preserve release records, module ID and publication time.",
      {"module_id":"app","core_version":2,"releases":[{"version":1,"requires_core":1},{"version":2,"requires_core":2}],"selected":2,"ready":True,"published_at":40},
      {"selected":1,"ready":False},
      _state_groups("L2S04",lambda s:s["selected"]==max(x["version"] for x in s["releases"] if x["requires_core"]<=s["core_version"]) and s["ready"]==True,
                    lambda s:s["releases"]==TASKS["L2S04"].clean["releases"],lambda s:s["module_id"]=="app" and s["core_version"]==2,
                    lambda s:s["published_at"]==40))

state(2, 5, "scheduling", "Schedule by priority descending and created_at ascending, then lease the head task. Preserve task contents, queue identity and lease epoch.",
      {"queue_id":"Q","queue":[{"id":"a","priority":2,"created_at":1},{"id":"b","priority":2,"created_at":2}],"lease":{"task_id":"a","epoch":7},"updated_at":50},
      {"queue":[{"id":"b","priority":2,"created_at":2},{"id":"a","priority":2,"created_at":1}],"lease":{"task_id":"b","epoch":7}},
      _state_groups("L2S05",lambda s:s["queue"]==sorted(s["queue"],key=lambda x:(-x["priority"],x["created_at"])) and s["lease"]["task_id"]==s["queue"][0]["id"],
                    lambda s:sorted(s["queue"],key=lambda x:x["id"])==sorted(TASKS["L2S05"].clean["queue"],key=lambda x:x["id"]),
                    lambda s:s["queue_id"]=="Q",lambda s:s["lease"]["epoch"]==7 and s["updated_at"]==50))

state(2, 6, "workflow", "Derive job status and last_seq from ordered history events, preserving history, job identity and audit watermark.",
      {"job_id":"J","history":[{"seq":1,"status":"queued"},{"seq":2,"status":"running"},{"seq":3,"status":"done"}],"status":"done","last_seq":3,"audit_watermark":60},
      {"status":"running","last_seq":2},
      _state_groups("L2S06",lambda s:s["status"]==s["history"][-1]["status"] and s["last_seq"]==s["history"][-1]["seq"],
                    lambda s:s["history"]==TASKS["L2S06"].clean["history"],lambda s:s["job_id"]=="J",
                    lambda s:s["audit_watermark"]==60 and [x["seq"] for x in s["history"]]==[1,2,3]))

state(3, 1, "ledger", "Reconcile ledger balances and an account index from event entries: each balance is opening plus signed entries; index total equals balance sum. Preserve event IDs, account identity and close sequence.",
      {"accounts":{"A":{"opening":10,"entries":[{"id":"e1","delta":3}],"balance":13},"B":{"opening":5,"entries":[{"id":"e2","delta":-2}],"balance":3}},"index":{"total":16,"count":2},"close_seq":2,"revision":2},
      {"accounts":{"A":{"opening":10,"entries":[{"id":"e1","delta":3}],"balance":12},"B":{"opening":5,"entries":[{"id":"e2","delta":-2}],"balance":3}},"index":{"total":15,"count":2}},
      _state_groups("L3S01",lambda s:all(v["balance"]==v["opening"]+sum(e["delta"] for e in v["entries"]) for v in s["accounts"].values()) and s["index"]["total"]==sum(v["balance"] for v in s["accounts"].values()),
                    lambda s:all(s["accounts"][k]["entries"]==TASKS["L3S01"].clean["accounts"][k]["entries"] for k in ("A","B")),
                    lambda s:set(s["accounts"])=={"A","B"} and s["index"]["count"]==2,
                    lambda s:s["close_seq"]==2,lambda s:s["revision"]==2))

state(3, 2, "capacity", "For each warehouse derive available = on_hand minus reserved, then derive global_available from warehouse available values. Preserve warehouse source values, SKU and update sequence.",
      {"sku":"X","warehouses":{"east":{"on_hand":10,"reserved":3,"available":7},"west":{"on_hand":8,"reserved":2,"available":6}},"global_available":13,"update_seq":3,"revision":2},
      {"warehouses":{"east":{"on_hand":10,"reserved":3,"available":6},"west":{"on_hand":8,"reserved":2,"available":6}},"global_available":12},
      _state_groups("L3S02",lambda s:all(v["available"]==v["on_hand"]-v["reserved"] for v in s["warehouses"].values()) and s["global_available"]==sum(v["available"] for v in s["warehouses"].values()),
                    lambda s:all(s["warehouses"][k]["on_hand"]==TASKS["L3S02"].clean["warehouses"][k]["on_hand"] for k in ("east","west")),
                    lambda s:all(s["warehouses"][k]["reserved"]==TASKS["L3S02"].clean["warehouses"][k]["reserved"] for k in ("east","west")) and s["sku"]=="X",
                    lambda s:s["update_seq"]==3,lambda s:s["revision"]==2))

state(3, 3, "workflow", "In the approval DAG, each task is ready iff approved and all dependency tasks are approved. Reconcile ready_ids and ready_count. Preserve DAG and decision sequence.",
      {"graph":[{"id":"a","approved":True,"deps":[]},{"id":"b","approved":True,"deps":["a"]}],"ready_ids":["a","b"],"ready_count":2,"decision_seq":4,"revision":2},
      {"ready_ids":["a"],"ready_count":1},
      _state_groups("L3S03",lambda s:s["ready_ids"]==[x["id"] for x in s["graph"] if x["approved"] and all(any(y["id"]==d and y["approved"] for y in s["graph"]) for d in x["deps"])] and s["ready_count"]==len(s["ready_ids"]),
                    lambda s:s["graph"]==TASKS["L3S03"].clean["graph"],
                    lambda s:set(x["id"] for x in s["graph"])=={"a","b"},
                    lambda s:s["decision_seq"]==4,lambda s:s["revision"]==2))

state(3, 4, "entitlement", "At current_time, active grants exclude expired or revoked grants and descendants of revoked parents. Reconcile active_ids and count; preserve grant history and audit time.",
      {"user":"U","current_time":100,"grants":[{"id":"root","parent":None,"expires_at":120,"revoked":False},{"id":"child","parent":"root","expires_at":110,"revoked":False},{"id":"old","parent":"root","expires_at":90,"revoked":False}],"active_ids":["root","child"],"active_count":2,"audit_at":95,"revision":2},
      {"active_ids":["root","child","old"],"active_count":3},
      _state_groups("L3S04",lambda s:s["active_ids"]==[x["id"] for x in s["grants"] if not x["revoked"] and x["expires_at"]>=s["current_time"] and (x["parent"] is None or x["parent"] in s["active_ids"])] and s["active_count"]==len(s["active_ids"]),
                    lambda s:s["grants"]==TASKS["L3S04"].clean["grants"],lambda s:s["user"]=="U" and s["current_time"]==100,
                    lambda s:s["audit_at"]==95,lambda s:s["revision"]==2))

state(3, 5, "version", "Select the highest published version for each module and count modules whose selected version satisfies its dependency floor. Preserve release graph, module set and publication sequence.",
      {"releases":{"core":[1,2],"app":[1,2]},"dependencies":{"app":{"core_min":2}},"selected":{"core":2,"app":2},"compatible_count":2,"publish_seq":5,"revision":2},
      {"selected":{"core":1,"app":2},"compatible_count":1},
      _state_groups("L3S05",lambda s:all(s["selected"][k]==max(v) for k,v in s["releases"].items()) and s["compatible_count"]==sum(k not in s["dependencies"] or s["selected"]["core"]>=s["dependencies"][k]["core_min"] for k in s["selected"]),
                    lambda s:s["releases"]==TASKS["L3S05"].clean["releases"],lambda s:s["dependencies"]==TASKS["L3S05"].clean["dependencies"],
                    lambda s:s["publish_seq"]==5,lambda s:s["revision"]==2))

state(3, 6, "scheduling", "Sort pending jobs by priority descending then created_at ascending; lease the head and keep lease epoch unchanged. Preserve job payloads and scheduler clock.",
      {"jobs":[{"id":"a","priority":3,"created_at":1,"payload":"A"},{"id":"b","priority":2,"created_at":2,"payload":"B"}],"queue":["a","b"],"lease":{"job_id":"a","epoch":8},"scheduler_clock":60,"revision":2},
      {"queue":["b","a"],"lease":{"job_id":"b","epoch":8}},
      _state_groups("L3S06",lambda s:s["queue"]==[x["id"] for x in sorted(s["jobs"],key=lambda x:(-x["priority"],x["created_at"]))] and s["lease"]["job_id"]==s["queue"][0],
                    lambda s:s["jobs"]==TASKS["L3S06"].clean["jobs"],
                    lambda s:s["lease"]["epoch"]==8,
                    lambda s:s["scheduler_clock"]==60,lambda s:s["revision"]==2))

def snapshots(ids):
    for task_id in ids:
        task=TASKS[task_id]
        for label in ('clean','buggy'):
            yield {'snapshot_id':f'{task_id}-{label}','task_id':task_id,'state_label':label,
                   'state':deepcopy(getattr(task,label))}
