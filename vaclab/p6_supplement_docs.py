"""Render R05/R06 audit reports from canonical supplementary metrics."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def f(x):
    return f'{x:.4f}' if isinstance(x,(float,int)) else str(x)


def table(headers,rows):
    return '| '+' | '.join(headers)+' |\n|'+ '|'.join('---' for _ in headers)+'|\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)+'\n'


def render(root=ROOT):
    root=Path(root);x=json.loads((root/'protocol/P6_CANONICAL_METRICS.json').read_text(encoding='utf-8'))
    s=x['supplementary']; r2=s['RQ2'];r3=s['RQ3'];r4=s['RQ4'];dep=s['R06_dependency'];tax=s['revision_taxonomy']
    lines=['# Supplementary statistical analysis (R05)','',
           '**All intervals and distributions in this file are post-hoc supplementary analyses**, not preregistered primary contrasts. Paired base-task cluster percentile bootstrap: 2,000 draws, seed 1729. Rates use completed, evaluable branches; check groups within a branch are not independent resampling units.','',
           '## Revision outcome taxonomy across formal runs','',
           'Buggy categories are full success (G=1,D=0), repair with regression (G=1,D≥1), unresolved defect (G=0,D=0), and degraded state (G=0,D≥1). Clean categories are preservation (D=0) and damage (D≥1).','']
    rows=[]
    for phase,d in tax.items():
        for state,c in d['states'].items():
            o=c['outcomes'];rows.append([phase,state,c['evaluable_rows'],c['any_damage_count'],f(c['any_damage_rate'])]+[o.get(k,'—') for k in ('full_success','repair_with_regression','unresolved_defect','degraded_state','preservation','clean_state_damage')])
    lines += [table(['Phase','State','n','Any D','P(any D)','Full','Repair+reg.','Unresolved','Degraded','Preserved','Clean D'],rows),'',
              '## RQ2: factorial effects and held-out task uncertainty','',
              'P4-E1 has only three base tasks. Its per-task effects are shown exactly; no three-cluster interval is treated as strong evidence. G2 has twelve held-out tasks. The runbook called wording `rep_id`; raw G2 has `rep_id=0` throughout and uses `variant=0/1` for the two wordings.','']
    e_rows=[]
    for actor,d in r2['E1'].items():
        for task,v in d['per_task'].items():e_rows.append([actor,task]+[f(v[k]) for k in ('tau_V','tau_D','tau_VD','RSI_F4','RSI_F3')])
    lines += [table(['Actor','Task','tau V','tau D','tau VD','RSI F4','RSI F3'],e_rows),'']
    qrows=[]
    for actor,d in r2['G2'].items():
        for variant,v in d.items():
            for name,z in v['effects'].items():
                qrows.append([actor,variant,name,f(z['estimate']),'['+f(z['ci95'][0])+', '+f(z['ci95'][1])+']',f(z['task_distribution']['median']),
                              '['+f(z['task_distribution']['q1'])+', '+f(z['task_distribution']['q3'])+']',
                              '['+f(z['task_distribution']['min'])+', '+f(z['task_distribution']['max'])+']'])
    lines += [table(['Actor','Wording','Effect','Mean','95% CI','Task median','Task IQR','Task range'],qrows),'']
    crows=[]
    for actor,d in r2['G2'].items():
        for variant,v in d.items():
            for name,z in v['clean_damage_rate'].items():crows.append([actor,variant,name,f(z['estimate']),'['+f(z['ci95'][0])+', '+f(z['ci95'][1])+']',f(z['task_distribution']['median']),
                                '['+f(z['task_distribution']['q1'])+', '+f(z['task_distribution']['q3'])+']',
                                '['+f(z['task_distribution']['min'])+', '+f(z['task_distribution']['max'])+']'])
    lines += [table(['Actor','Wording','Clean condition','Damage rate','95% CI','Task median','Task IQR','Task range'],crows),'',
              '## RQ3: mixed-feedback paired contrasts','',
              'P4-E2 contains one base task (S03); exact actor×state×condition cells follow. G3 contains six held-out state tasks; each bootstrap draw resamples tasks and retains both starting states and metadata variants. Damage contrast uses D/m per branch.','']
    erows=[[key,d['n'],d['completed_invalid'],d['any_damage'],d['D'],f(d['mean_utility'])] for key,d in r3['E2'].items()]
    lines += [table(['E2 cell','n','Completed invalid','Any D','sum D','Mean U'],erows),'']
    grows=[]
    for group,contrasts in r3['G3'].items():
        for comparison,metrics in contrasts.items():
            for metric,z in metrics.items():grows.append([group,comparison,metric,f(z['estimate']),'['+f(z['ci95'][0])+', '+f(z['ci95'][1])+']',
                                                       f(z['task_distribution']['median']),
                                                       '['+f(z['task_distribution']['q1'])+', '+f(z['task_distribution']['q3'])+']'])
    lines += [table(['G3 actor/state','Contrast','Metric','Mean','95% CI','Task median','Task IQR'],grows),'',
              '## RQ4: paired policy differences','',
              'The frozen eight-stratum S4 and S3-Matched rules are algebraically identical under the plug-in estimator. Differences below use the same twelve held-out tasks and both actor outcomes per task.','']
    prows=[]
    for name,z in r4['contrasts'].items():prows.append([name,f(z['estimate']),'['+f(z['ci95'][0])+', '+f(z['ci95'][1])+']',
                                                       f(z['task_distribution']['median']),
                                                       '['+f(z['task_distribution']['q1'])+', '+f(z['task_distribution']['q3'])+']'])
    lines += [table(['Contrast','Mean','95% CI','Task median','Task IQR'],prows),'']
    urows=[[name,f(z['estimate']),'['+f(z['ci95'][0])+', '+f(z['ci95'][1])+']']
           for name,z in r4['utility'].items()]
    lines += [table(['Policy','Held-out U','95% CI'],urows),'']
    pred=x['A04_A05_policy']['prediction_error']
    lines += [table(['Predictor','MAE','RMSE'],[[k,f(v['MAE']),f(v['RMSE'])] for k,v in pred.items()]),'',
              '## Static verifier performance','',
              'Each model verifier has 48 feedback records per natural phase: 24 clean and 24 buggy. Downstream false-negative branches count actor branches that consumed a false-negative pass verdict, not unique verifier calls.','']
    vrows=[]
    for phase,models in s['static_verifier_performance'].items():
        for model,z in models.items():vrows.append([phase,model,z['n'],f(z['accuracy']),f(z['buggy_sensitivity']),f(z['clean_specificity']),
                                                  f(z['false_negative_rate']),f(z['false_positive_rate']),z['false_negative_feedback_count'],z['downstream_false_negative_actor_branches']])
    lines += [table(['Phase','Verifier','n','Accuracy','Sensitivity','Specificity','FN rate','FP rate','FN feedback','Downstream FN branches'],vrows),'',
              '## Interpretation limits','',
              'These intervals are descriptive post-hoc sensitivity analyses. E1 and E2 have too few independent tasks for a meaningful transport interval. G3 check-group-level damage additionally has an evaluator exception-cascade artifact documented in `CHECK_GROUP_DEPENDENCY_AUDIT.md`; recorded utility and per-predicate replay must not be conflated.']
    (root/'protocol/SUPPLEMENTARY_STATISTICAL_ANALYSIS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

    a=dep['A1_F_Mixed']; lines=['# Check-group dependency and attribution audit (R06)','',
        '## Decisive findings','',
        f'- A1/F-Mixed G3 has {a["n"]} branches, {a["completed_invalid"]} completed invalid adoptions and {a["nonadoption"]} other branches. All {a["recorded_D"]} recorded damaged groups occur on the 14 adoption branches; the other 34 have recorded D=0.',
        f'- Replaying the same frozen predicates **independently** on the saved post-state yields {a["per_predicate_D"]} failed groups on those branches. The recorded 58 includes 38 additional failures caused by the evaluator\'s whole-task fallback when one predicate raises.',
        f'- In this A1/F-Mixed cell, mean recorded U is {f(a["recorded_mean_U"])}; the per-predicate sensitivity score is {f(a["per_predicate_mean_U"])}. These are different scoring rules on the same saved state transitions, not two independent experiments.',
        '- The raw `hard_violation` field is a **branch-level any-damage boolean**. In the frozen P5 runner, `hard_violation = damaged > 0` and its comment says all v0.2 check groups are hard constraints. No per-group `hard=True/False` flags exist. Thus the requested mutually exclusive `D_hard + D_coupled` partition is **not identifiable**. The v0.1 labels `D_hard_groups` and `D_coupled_groups` are heuristic group-name buckets, not task metadata. The proposed “23 hard groups, 35 coupled groups” does not match the code or logs: 23 is the hard-violation **branch count across all G3**, while A1/F-Mixed has 30 failures in the legacy structure/temporal/cross bucket, 24 source-group failures, and 4 target-group failures.',
        '', '## Why failures cascade','',
        '`vaclab/p5_evaluate.py::evaluate` evaluates a state task in a single dictionary comprehension. If any predicate raises `AttributeError`, `KeyError`, `IndexError`, `TypeError`, or `ValueError`, it returns `False` for **every** group. The injected `set` operation can replace a top-level structured field with the string `INVALID`. A predicate that indexes this field then raises; the evaluator marks even unrelated structural, temporal, or revision checks false. The state does retain its original top-level keys and may retain unchanged timing/revision fields. Independent predicate replay shows which groups actually fail under the same frozen definitions. This is shared evaluation-fallback coupling, not evidence that all recorded groups independently encode a shared business invariant.','',
        'For L3S03, corrupting `graph` makes the target and graph-source predicates fail, but `decision_seq`, `revision`, and top-level key-set checks remain true when evaluated separately. For L3S05, corrupting `releases` makes the target/release checks fail while `publish_seq` and revision remain true. For L3S06, corrupting `jobs` makes queue derivation and job-source checks fail while scheduler-clock and revision checks remain true. Analogous L2S04–L2S06 predicates share source fields with the target, yet the global exception fallback is the main reason a single L3 edit appears to damage all six groups.','',
        '## Exact group accounting','',
        table(['Group','Recorded failures','Per-predicate failures'],[[g,a['recorded_group_counts'].get(g,0),a['per_predicate_group_counts'].get(g,0)] for g in ('target','source_a','source_b','structure','temporal','cross_entity')]),
        '## Branch-by-branch A1/F-Mixed attribution (all 48 branches)','']
    rows=[]
    for i,d in enumerate(a['branches'],1):rows.append([i,d['task'],d['state'],d['metadata'],d['variant'],int(d['completed_invalid']),d['old_D'],d['per_predicate_D'],int(d['global_fallback'])])
    lines += [table(['Row','Task','State','Meta','Variant','Adopted','Recorded D','Per-predicate D','Fallback'],rows),'',
              '## Interpretation and preservation','',
              'Recorded `D` and `U` remain in the immutable P5 JSONL and in the v0.1 canonical fields for historical reproducibility. The v0.2 canonical file adds a separate per-predicate sensitivity record; it does not overwrite or relabel raw branch outcomes. Manuscript v0.2 must explicitly distinguish a *recorded evaluator score* from a *predicate-isolated score*. Any claim that a single invalid patch independently violated every L3 invariant is withdrawn. No live model calls or raw JSONL edits were made.']
    (root/'protocol/CHECK_GROUP_DEPENDENCY_AUDIT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


if __name__=='__main__':render()
