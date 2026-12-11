"""Post-hoc R05/R06 reanalysis from immutable P3--P5 JSONL.

The archived evaluator output is retained. A per-predicate sensitivity replay
isolates the evaluator's all-false-on-one-exception fallback in P5 state tasks.
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

SEED=1729
ITERATIONS=2000
RUNS={
    'P3':'p3_exp_01','P4_E1':'p4_e1_suppression_01','P4_E2':'p4_e2_adoption_01',
    'P5_calibration':'p5_calibration_01','P5_G1':'p5_generalization_01',
    'P5_G2':'p5_suppression_01','P5_G3':'p5_adoption_01',
}


def read(path):
    return [json.loads(s) for s in Path(path).read_text(encoding='utf-8-sig').splitlines()]


def mean(xs):
    xs=list(xs)
    return statistics.mean(xs) if xs else 0.0


def pct(xs,q):
    xs=sorted(xs)
    if not xs:return None
    at=(len(xs)-1)*q; lo=int(at); hi=min(lo+1,len(xs)-1)
    return xs[lo]+(xs[hi]-xs[lo])*(at-lo)


def summary(per_task):
    tasks=sorted(per_task)
    vals=[per_task[t] for t in tasks]
    rng=random.Random(SEED)
    boot=[mean(per_task[t] for t in rng.choices(tasks,k=len(tasks))) for _ in range(ITERATIONS)]
    return {'estimate':mean(vals),'ci95':[pct(boot,.025),pct(boot,.975)],
            'task_distribution':{'median':statistics.median(vals),'q1':pct(vals,.25),'q3':pct(vals,.75),
                                 'min':min(vals),'max':max(vals)},'per_task':per_task,
            'clusters':len(tasks),'iterations':ITERATIONS,'seed':SEED,
            'post_hoc':True}


def rate(rr,field):
    return mean(bool(r[field]) for r in rr)


def factorial(rr):
    q={c:rate([r for r in rr if r['condition']==c],'target_repaired') for c in ('B0','F1','F2','F3','F4')}
    return {'q':q,'tau_V':(q['F3']+q['F4']-q['F1']-q['F2'])/2,
            'tau_D':(q['F2']+q['F4']-q['F1']-q['F3'])/2,
            'tau_VD':(q['F4']-q['F3'])-(q['F2']-q['F1']),
            'RSI_F4':q['B0']-q['F4'],'RSI_F3':q['B0']-q['F3']}


def rq2(root):
    g2=read(root/'runs'/RUNS['P5_G2']/'runs.jsonl')
    e1=read(root/'runs'/RUNS['P4_E1']/'runs.jsonl')
    tasks_g2=sorted({r['task_id'] for r in g2})
    assert len(tasks_g2)==12 and {r['variant'] for r in g2}=={0,1}
    assert {r['rep_id'] for r in g2}=={0}, 'Wording is variant, not rep_id'
    out={'G2':{},'E1':{},'wording_field':'variant',
         'rep_id_note':'All G2 rep_id values are 0; variant 0/1 identifies wording.'}
    for actor in ('A1','A2'):
        ar=[r for r in g2 if r['actor_id']==actor]
        out['G2'][actor]={}
        for variant in (None,0,1):
            tag='pooled' if variant is None else f'variant_{variant}'
            cells={t:factorial([r for r in ar if r['task_id']==t and r['state_label']=='buggy' and
                                (variant is None or r['variant']==variant)]) for t in tasks_g2}
            stats={metric:summary({t:cells[t][metric] for t in tasks_g2})
                   for metric in ('tau_V','tau_D','tau_VD','RSI_F4','RSI_F3')}
            clean={c:summary({t:rate([r for r in ar if r['task_id']==t and r['state_label']=='clean' and
                                          r['condition']==c and (variant is None or r['variant']==variant)],
                                    'clean_state_damage') for t in tasks_g2})
                   for c in ('F1','F2','F3','F4')}
            out['G2'][actor][tag]={'effects':stats,'clean_damage_rate':clean,
                                   'buggy_rates':{c:mean(cells[t]['q'][c] for t in tasks_g2) for c in ('B0','F1','F2','F3','F4')}}
        e_tasks=sorted({r['task_id'] for r in e1})
        assert e_tasks==['C04','S04','S06']
        out['E1'][actor]={'clusters':3,'per_task':{t:factorial([r for r in e1 if r['actor_id']==actor and
                                            r['task_id']==t and r['state_label']=='buggy']) for t in e_tasks}}
    return out


def taxonomy(root):
    result={}
    for phase,directory in RUNS.items():
        rr=read(root/'runs'/directory/'runs.jsonl')
        phase_out={'completed_branches':len(rr),'states':{}}
        for state in ('clean','buggy'):
            group=[r for r in rr if r['state_label']==state]
            evaluable=[r for r in group if r.get('gained') is not None and r.get('damaged') is not None]
            assert len(group)==len(evaluable)
            if state=='clean':
                counts={'preservation':sum(r['damaged']==0 for r in evaluable),
                        'clean_state_damage':sum(r['damaged']>=1 for r in evaluable)}
            else:
                counts={'full_success':sum(r['gained']==1 and r['damaged']==0 for r in evaluable),
                        'repair_with_regression':sum(r['gained']==1 and r['damaged']>=1 for r in evaluable),
                        'unresolved_defect':sum(r['gained']==0 and r['damaged']==0 for r in evaluable),
                        'degraded_state':sum(r['gained']==0 and r['damaged']>=1 for r in evaluable)}
            assert sum(counts.values())==len(evaluable)
            phase_out['states'][state]={'scheduled_rows':len(group),'evaluable_rows':len(evaluable),
                                        'any_damage_count':sum(r['damaged']>=1 for r in evaluable),
                                        'any_damage_rate':rate(evaluable,'damaged'),'outcomes':counts}
        result[phase]=phase_out
    return result


def rq3(root):
    e2=read(root/'runs'/RUNS['P4_E2']/'runs.jsonl')
    g3=read(root/'runs'/RUNS['P5_G3']/'runs.jsonl')
    assert len({r['task_id'] for r in e2})==1 and len({r['task_id'] for r in g3})==6
    out={'E2':{},'G3':{}}
    for actor in ('A1','A2'):
        for state in ('clean','buggy'):
            for condition in ('B0','F_Correct','F_Mixed'):
                rows=[r for r in e2 if r['actor_id']==actor and r['state_label']==state and r['condition']==condition]
                out['E2'][f'{actor}:{state}:{condition}']={'n':len(rows),'completed_invalid':sum(bool(r['invalid_adoption']) for r in rows),
                                                      'any_damage':sum(r['damaged']>=1 for r in rows),
                                                      'D':sum(r['damaged'] for r in rows),'mean_utility':mean(r['utility'] for r in rows)}
        ar=[r for r in g3 if r['actor_id']==actor]
        for state in ('all','clean','buggy'):
            sr=[r for r in ar if state=='all' or r['state_label']==state]
            tasks=sorted({r['task_id'] for r in sr})
            out['G3'][f'{actor}:{state}']={}
            for base in ('F_Correct','B0'):
                def cell(t,cond,metric):
                    rr=[r for r in sr if r['task_id']==t and r['condition']==cond]
                    if metric=='adoption':return rate(rr,'completed_invalid_adoption')
                    if metric=='damage':return mean(r['damaged']/r['m'] for r in rr)
                    return mean(r['utility'] for r in rr)
                out['G3'][f'{actor}:{state}'][f'F_Mixed-minus-{base}']={metric:summary({t:cell(t,'F_Mixed',metric)-cell(t,base,metric) for t in tasks})
                    for metric in ('adoption','damage','utility')}
    return out


def rq4(root):
    rr=read(root/'runs'/RUNS['P5_G1']/'runs.jsonl')
    model=json.loads((root/'protocol/P5_PREDICTION_MODEL.json').read_text(encoding='utf-8'))
    frozen=json.loads((root/'protocol/P5_POLICY_EVALUATION.json').read_text(encoding='utf-8'))
    tasks=sorted({r['task_id'] for r in rr});assert len(tasks)==12
    by=defaultdict(list)
    for r in rr:by[(r['task_id'],r['actor_id'],r['verifier_id'])].append(r['utility'])
    policies=model['policies']
    def selected(policy,task,actor):
        key=f"{actor}:{'code' if task[2]=='C' else 'state'}:{task[:2]}"
        return policies[policy][key]
    task_value={}
    for policy in ('S0','S1','S2','S3','S3-Matched','S4'):
        task_value[policy]={t:mean(mean(by[(t,a,selected(policy,t,a))]) for a in ('A1','A2')) for t in tasks}
        assert abs(mean(task_value[policy].values())-frozen['policies'][policy]['utility'])<1e-12
    contrasts={}
    for left,right in [('S4','S1'),('S4','S2'),('S4','S3'),('S1','S0'),('S4','S0'),('S4','S3-Matched')]:
        contrasts[f'{left}-minus-{right}']=summary({t:task_value[left][t]-task_value[right][t] for t in tasks})
    task_value['Hindsight']={t:mean(max(mean(by[(t,a,v)]) for v in ('B0','V1','V2','Oracle')) for a in ('A1','A2')) for t in tasks}
    utility={name:summary(values) for name,values in task_value.items()}
    return {'contrasts':contrasts,'utility':utility,'prediction_error_baselines_note':'Canonical A04_A05_policy.prediction_error holds M3, zero, and global-calibration predictors.'}


def _registry():
    here=Path(__file__).resolve().parent
    candidate=here/'p5_tasks.py'
    if not candidate.exists():candidate=here.parent/'task_suite/p5_tasks.py'
    sys.path.insert(0,str(candidate.parent))
    import p5_tasks
    return p5_tasks.TASKS


def dependency(root):
    rr=read(root/'runs'/RUNS['P5_G3']/'runs.jsonl')
    tasks=_registry()
    am=[r for r in rr if r['actor_id']=='A1' and r['condition']=='F_Mixed']
    detail=[];old=Counter();new=Counter();exceptions=Counter()
    for r in am:
        individually={}
        for group,predicate in tasks[r['task_id']].cases.items():
            try:individually[group]=bool(predicate(r['after_state']))
            except (AttributeError,KeyError,IndexError,TypeError,ValueError) as exc:
                individually[group]=False;exceptions[type(exc).__name__]+=1
        before=r['before']; after=r['after']
        old_d={g for g,passed in before.items() if passed and not after[g]}
        new_d={g for g,passed in before.items() if passed and not individually[g]}
        old.update(old_d);new.update(new_d)
        isolated_g=sum(not passed and individually[group] for group,passed in before.items())
        isolated_u=(isolated_g-len(new_d))/r['m']
        detail.append({'task':r['task_id'],'state':r['state_label'],'metadata':r['metadata'],'variant':r['variant'],
                       'rep_id':r['rep_id'],'completed_invalid':bool(r['completed_invalid_adoption']),
                       'old_G':r['gained'],'per_predicate_G':isolated_g,
                       'old_D':len(old_d),'per_predicate_D':len(new_d),'old_U':r['utility'],
                       'per_predicate_U':isolated_u,'old_groups':sorted(old_d),
                       'per_predicate_groups':sorted(new_d),'global_fallback':after!=individually})
    assert len(detail)==48
    assert sum(d['old_D'] for d in detail)==58
    assert sum(d['per_predicate_D'] for d in detail)==20
    assert all(d['old_D']==0 for d in detail if not d['completed_invalid'])
    # The frozen runner defines a hard-violation branch as any D>0. It does not
    # assign per-group hard flags; all groups are described as hard constraints.
    return {'A1_F_Mixed':{'n':48,'completed_invalid':14,'nonadoption':34,'recorded_D':sum(old.values()),
                          'per_predicate_D':sum(new.values()),
                          'recorded_mean_U':mean(d['old_U'] for d in detail),
                          'per_predicate_mean_U':mean(d['per_predicate_U'] for d in detail),
                          'recorded_group_counts':dict(old),
                          'per_predicate_group_counts':dict(new),'predicate_exception_counts':dict(exceptions),
                          'all_recorded_D_on_completed_invalid':True,'branches':detail},
            'group_semantics':{'declared_hard_group_flags':False,'runner_comment':'all v0.2 check groups are declared hard constraints',
                               'hard_violation_field':'branch-level any-damage boolean',
                               'exclusive_partition':'No code-level hard/non-hard flags exist. D_hard/D_coupled is not identifiable from frozen records.'},
            'sensitivity_method':'Evaluate each frozen state predicate independently with the same exception types; retain false for the predicate that raises instead of setting every predicate false.'}


def static_verifiers(root):
    out={}
    for phase in ('P3','P5_calibration','P5_G1'):
        directory=RUNS[phase];feedback=read(root/'runs'/directory/'feedback.jsonl');runs=read(root/'runs'/directory/'runs.jsonl')
        out[phase]={}
        for verifier in ('V1','V2'):
            fs=[r for r in feedback if r['verifier_id']==verifier]
            assert len(fs)==48
            clean=[r for r in fs if r['snapshot_id'].endswith('-clean')]
            buggy=[r for r in fs if r['snapshot_id'].endswith('-buggy')]
            fn=sum(r['feedback']['verdict']=='pass' for r in buggy)
            fp=sum(r['feedback']['verdict']=='fail' for r in clean)
            downstream=sum(r['verifier_id']==verifier and r['state_label']=='buggy' and r.get('feedback_verdict')=='pass' for r in runs)
            out[phase][verifier]={'n':48,'clean_n':len(clean),'buggy_n':len(buggy),
                                  'accuracy':(48-fn-fp)/48,'buggy_sensitivity':(len(buggy)-fn)/len(buggy),
                                  'clean_specificity':(len(clean)-fp)/len(clean),
                                  'false_negative_rate':fn/len(buggy),'false_positive_rate':fp/len(clean),
                                  'false_negative_feedback_count':fn,'false_positive_feedback_count':fp,
                                  'downstream_false_negative_actor_branches':downstream}
    return out


def compute(root):
    root=Path(root)
    return {'label':'post-hoc supplementary statistical analysis','seed':SEED,'iterations':ITERATIONS,
            'RQ2':rq2(root),'RQ3':rq3(root),'RQ4':rq4(root),
            'revision_taxonomy':taxonomy(root),'R06_dependency':dependency(root),
            'static_verifier_performance':static_verifiers(root)}

