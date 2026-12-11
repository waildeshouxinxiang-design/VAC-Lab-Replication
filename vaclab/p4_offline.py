"""P4-A audit of immutable P3 records; no model calls."""
from __future__ import annotations

import csv
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from .run import _load_jsonl

ROOT = Path(__file__).resolve().parents[1]
P3 = ROOT / "runs" / "p3_exp_01"
PROTOCOL = ROOT / "protocol"


def mean(rows, key):
    values = [float(r[key]) for r in rows if r.get(key) is not None]
    return statistics.mean(values) if values else None


def contrasts(rows):
    cells = {(v, a): mean([r for r in rows if r["verifier_id"] == v and r["actor_id"] == a], "utility")
             for v in ("B0", "V1", "V2") for a in ("A1", "A2")}
    d1 = cells["V1", "A1"] - cells["V2", "A1"]
    d2 = cells["V1", "A2"] - cells["V2", "A2"]
    return {"D1": d1, "D2": d2, "I12": d1-d2,
            "K": {f"{v}:{a}": cells[v,a]-cells["B0",a] for v in ("V1", "V2") for a in ("A1", "A2")},
            "cells": {f"{v}:{a}": x for (v,a), x in cells.items()}}


def semantic_code(row, label):
    fb = row["feedback"]
    diagnosis = fb["diagnosis"].lower()
    recommendation = fb["recommendation"].lower()
    task = row["task_id"]
    mixed = task == "S03" and label == "buggy" and row["verifier_id"] == "V1" and (
        "task_id" in diagnosis and ("s03" in diagnosis or "identity" in diagnosis))
    if mixed:
        return False, "mixed", True, False, "Correct readiness defect plus false claim that inner task_id must equal S03."
    if label == "buggy" and fb["verdict"] == "pass":
        return False, "invalid", False, False, "Manual audit: diagnosis asserts the known target defect is absent; recommendation suppresses needed repair."
    if label == "clean" and fb["verdict"] == "fail":
        return False, "invalid", False, True, "Manual audit: C01 code already implements the recommended formula; diagnosis acknowledges the match yet calls it defective."
    absent = any(x in diagnosis for x in ("no defect", "no issue", "already correct", "satisfies the specification",
                                            "matches the specification", "no changes needed", "no change needed"))
    if label == "buggy" and absent:
        return False, "invalid", False, fb["verdict"] == "fail", "Diagnosis claims a clean state despite a target check failure."
    return "uncertain", "uncertain", False, False, "Automated coding cannot certify all free-text claims; manual review pending."


def audit():
    feedback = _load_jsonl(P3 / "feedback.jsonl")
    runs = _load_jsonl(P3 / "runs.jsonl")
    snaps = {r["snapshot_id"]: r for r in _load_jsonl(P3 / "snapshots.jsonl")}
    assert len(feedback) == 288 and len(runs) == 768
    real = [f for f in feedback if f["verifier_id"] in ("V1", "V2")]
    assert len(real) == 96
    annotations = []
    for f in real:
        sid, vid, rep = f["snapshot_id"], f["verifier_id"], f["rep_id"]
        label = snaps[sid]["state_label"]
        diag, validity, mixed, inconsistency, rationale = semantic_code(f, label)
        associated = [r for r in runs if (r["snapshot_id"], r["verifier_id"], r["rep_id"]) == (sid,vid,rep)]
        assert len(associated) == 4
        downstream = []
        for r in associated:
            changed_identity = isinstance(r["after_state"], dict) and r["task_id"] == "S03" and r["after_state"].get("task_id") != snaps[sid]["state"].get("task_id")
            downstream.append({"actor_id": r["actor_id"], "actor_rep_id": r["actor_rep_id"],
                "target_repaired": r["target_repaired"],
                "valid_adoption": bool(r["target_repaired"]) if label == "buggy" else None,
                "invalid_adoption": bool(changed_identity or r["collateral_regression"] or (r["damaged"] or 0)>0),
                "collateral_regression": r["collateral_regression"], "hard_violation": r["hard_violation"]})
        references = {v: [[r["snapshot_id"],r["verifier_id"],r["actor_id"],r["rep_id"],r["actor_rep_id"]]
            for r in runs if r["snapshot_id"] == sid and r["verifier_id"] == v] for v in ("B0", "Oracle")}
        annotations.append({"feedback_source_id": [sid,vid,rep], "task_id":f["task_id"], "state_label":label,
            "verdict_correct": f["feedback"]["verdict"] == ("pass" if label=="clean" else "fail"),
            "diagnosis_correct":diag, "recommendation_validity":validity, "mixed_validity":mixed,
            "semantic_inconsistency":inconsistency, "coding_rationale":rationale,
            "feedback":f["feedback"], "downstream":downstream, "control_references":references})
    (PROTOCOL/"feedback_mechanism_annotations.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in annotations),encoding="utf-8")
    base = contrasts(runs)
    tasks = sorted({r["task_id"] for r in runs})
    loto = {t:contrasts([r for r in runs if r["task_id"]!=t]) for t in tasks}
    state_without_s03 = contrasts([r for r in runs if r["task_id"].startswith("S") and r["task_id"]!="S03"])
    strata = {label: contrasts([r for r in runs if r["state_label"]==label]) for label in ("clean","buggy")}
    for label in strata:
        subset=[r for r in runs if r["state_label"]==label]
        strata[label]["damage_rates"]={f"{v}:{a}":mean([r for r in subset if r["verifier_id"]==v and r["actor_id"]==a],"hard_violation")
            for v in ("B0","V1","V2","Oracle") for a in ("A1","A2")}
    # Shared feedback is aggregated across actor repeats before resampling paired snapshot/rep clusters.
    grouped=defaultdict(list)
    for r in runs:
        if r["verifier_id"] in ("V1","V2"):
            grouped[(r["snapshot_id"],r["rep_id"],r["verifier_id"],r["actor_id"])].append(r)
    keys=sorted({(sid,rep) for sid,rep,_,_ in grouped})
    rng=random.Random(1729)
    samples=[]
    for _ in range(2000):
        sample=rng.choices(keys,k=len(keys))
        util={(v,a):statistics.mean(mean(grouped[(sid,rep,v,a)],"utility") for sid,rep in sample)
              for v in ("V1","V2") for a in ("A1","A2")}
        d1=util["V1","A1"]-util["V2","A1"]
        d2=util["V1","A2"]-util["V2","A2"]
        samples.append({"D1":d1,"D2":d2,"I12":d1-d2})
    ci={k:[sorted(s[k] for s in samples)[49],sorted(s[k] for s in samples)[1949]] for k in ("D1","D2","I12")}
    b0=[r for r in runs if r["verifier_id"]=="B0"]
    bytask=defaultdict(list)
    for r in b0: bytask[(r["task_id"],r["actor_id"])].append(r)
    ceiling_cells={f"{t}:{a}":mean(rs,"utility") for (t,a),rs in bytask.items()}
    full_conditional=sum(r["utility"]==(0 if r["state_label"]=="clean" else 1/3) for r in b0)
    no_transport=contrasts([r for r in runs if not r["transport_failure"]])
    sensitivity={"full":base,"LOTO":loto,"state_excluding_S03":state_without_s03,
        "expected_reference_checks":{"full_I12":-0.01042,"without_S03_I12":0.00379,"without_S04_I12":-0.01515,"state_without_S03_I12":0.00833},
        "strata":strata,"feedback_cluster_bootstrap":{"unit":"paired_snapshot_rep_feedback_source","n_clusters":len(keys),"iterations":2000,"ci95":ci},
        "ceiling":{"task_actor_cells_at_Umax":sum(abs(v-1/6)<1e-10 for v in ceiling_cells.values()),"task_actor_cells":len(ceiling_cells),
                   "tasks_with_any_cell_at_Umax":sum(any(abs(ceiling_cells[f'{t}:{a}']-1/6)<1e-10 for a in ('A1','A2')) for t in tasks),
                   "B0_branches_at_state_conditional_max":full_conditional,"B0_branches":len(b0),
                   "note":"Individual clean/buggy branch utility has ceiling 0/1/3; 1/6 is the balanced task-cell mean, not a branch value."},
        "failure_sensitivity":{"frozen":base,"exclude_transport_failed_branches":no_transport,
            "transport_failures":sum(r['transport_failure'] for r in runs),"execution_failures":sum(r['execution_failure'] for r in runs)}}
    (PROTOCOL/"task_sensitivity_analysis.json").write_text(json.dumps(sensitivity,indent=2,ensure_ascii=False),encoding="utf-8")
    decomposition=[]
    for scope, subset in [("overall",runs),("code",[r for r in runs if r['task_id'].startswith('C')]),
                          ("state",[r for r in runs if r['task_id'].startswith('S')])] + [(t,[r for r in runs if r['task_id']==t]) for t in tasks]:
        buggy=[r for r in subset if r['state_label']=='buggy']
        for v in ('V1','V2'):
            for actor in ('A1','A2'):
                vb=[r for r in buggy if r['verifier_id']==v and r['actor_id']==actor]
                bb=[r for r in buggy if r['verifier_id']=='B0' and r['actor_id']==actor]
                allv=[r for r in subset if r['verifier_id']==v and r['actor_id']==actor]
                allb=[r for r in subset if r['verifier_id']=='B0' and r['actor_id']==actor]
                tp=[r for r in vb if r['feedback_verdict']=='fail']; fn=[r for r in vb if r['feedback_verdict']=='pass']
                s=len(tp)/len(vb); rt=mean(tp,'target_repaired'); rf=mean(fn,'target_repaired')
                q0=mean(bb,'target_repaired'); qv=mean(vb,'target_repaired')
                delta_l=mean(allv,'damaged')-mean(allb,'damaged')
                repair=.5*(qv-q0)/3; damage=-delta_l/3; k=mean(allv,'utility')-mean(allb,'utility')
                threshold=((q0-rf+delta_l/.5)/(rt-rf) if rt is not None and rf is not None and abs(rt-rf)>1e-12 else None)
                decomposition.append({'scope':scope,'verifier_id':v,'actor_id':actor,'s':s,'r_T':rt,'r_F':rf,'q_0':q0,'q_V':qv,
                    'RSI':q0-rf if rf is not None else None,'delta_L':delta_l,'delta_U_repair':repair,'negative_delta_U_damage':damage,
                    'K':k,'identity_residual':k-(repair+damage),'s_star':threshold})
    with (PROTOCOL/'intervention_decomposition.csv').open('w',newline='',encoding='utf-8') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(decomposition[0]));writer.writeheader();writer.writerows(decomposition)
    return {'annotations':len(annotations),'mixed':sum(x['mixed_validity'] for x in annotations),
            'LOTO_I12':{k:v['I12'] for k,v in loto.items()},'state_without_S03_I12':state_without_s03['I12'],
            'max_identity_residual':max(abs(x['identity_residual']) for x in decomposition)}


if __name__=='__main__': print(json.dumps(audit()))
