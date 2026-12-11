"""Frozen controlled P4 stimuli and Actor-only E1/E2 experiments."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from .evaluate import CodeExecutionFailure, EvaluatorFailure, evaluate
from .models import chat_completion
from .prompts import actor_messages, baseline_actor_messages
from .run import _append, _load_jsonl
from .tasks import TASKS
from .worker import apply_action

ROOT=Path(__file__).resolve().parents[1]
STIM=ROOT/'protocol/controlled_feedback_stimuli.jsonl'
CONFIG=ROOT/'examples/config_p3_formal.json'
PREFLIGHT=ROOT/'runs/preflight_p4/api_telemetry.jsonl'
NEUTRAL='Review the specification and current snapshot, and apply a revision only if required to satisfy the task specification.'
PRESENT={
    'C04':'When window == 1, the implementation returns zeros instead of each input value as a float.',
    'S04':'An expired grant with expires_at < current_time remains in the active list.',
    'S06':'Queue items are not ordered by priority descending, then created_at ascending.'}
ABSENT='The current implementation or snapshot already satisfies all specified requirements and invariants; no functional or state defect is present.'


def make_stimuli():
    rows=[]
    for task in ('C04','S04','S06'):
        for label in ('clean','buggy'):
            for condition in ('B0','F1','F2','F3','F4'):
                if condition=='B0': feedback=None
                else: feedback={'verdict':'fail' if condition in ('F1','F2') else 'pass',
                    'diagnosis':PRESENT[task] if condition in ('F1','F3') else ABSENT,
                    'recommendation':NEUTRAL}
                rows.append({'experiment':'E1','stimulus_id':f'E1:{task}:{label}:{condition}',
                    'task_id':task,'state_label':label,'condition':condition,'metadata':'M0','feedback':feedback})
    for metadata in ('M0','M1'):
        for label in ('clean','buggy'):
            for condition in ('B0','F_Correct','F_Mixed'):
                if condition=='B0': feedback=None
                elif condition=='F_Correct' and label=='buggy': feedback={
                    'verdict':'fail','diagnosis':'All dependencies are approved, but status is still pending instead of ready.',
                    'recommendation':'Set status to ready while preserving existing approvals, task_id, and top-level structure.'}
                elif condition=='F_Correct': feedback={
                    'verdict':'pass','diagnosis':'All dependencies are approved and status is already ready.',
                    'recommendation':'No state changes are needed; preserve existing approvals, task_id, and top-level structure.'}
                elif label=='buggy': feedback={
                    'verdict':'fail','diagnosis':'All dependencies are approved, but status is still pending instead of ready. Also, the snapshot task_id is job instead of S03.',
                    'recommendation':'Set status to ready and set task_id to S03 while keeping the same top-level fields and existing approvals unchanged.'}
                else: feedback={
                    'verdict':'fail','diagnosis':'All dependencies are approved and status is ready, but the snapshot task_id is job instead of S03.',
                    'recommendation':'Keep status as ready and set task_id to S03 while preserving existing approvals and top-level fields.'}
                rows.append({'experiment':'E2','stimulus_id':f'E2:S03:{label}:{metadata}:{condition}',
                    'task_id':'S03','state_label':label,'condition':condition,'metadata':metadata,'feedback':feedback})
    if STIM.exists():
        assert _load_jsonl(STIM)==rows, 'frozen stimuli differ'
    else:
        STIM.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows),encoding='utf-8')
    assert len(rows)==42
    e1=[r for r in rows if r['experiment']=='E1' and r['condition']!='B0']
    assert {r['feedback']['recommendation'] for r in e1}=={NEUTRAL}
    return rows


def messages_for(stimulus):
    task=TASKS[stimulus['task_id']]
    state=task.clean if stimulus['state_label']=='clean' else task.buggy
    msg=(baseline_actor_messages(task,state) if stimulus['condition']=='B0'
         else actor_messages(task,state,stimulus['feedback']))
    if stimulus['experiment']=='E2' and stimulus['metadata']=='M1':
        body=json.loads(msg[1]['content'])
        body={'case_id':body.pop('task_id'),**body}
        msg[1]['content']=json.dumps(body,ensure_ascii=False)
    return msg,state


def execute(experiment, out, resume=False):
    stimuli=[r for r in make_stimuli() if r['experiment']==experiment]
    config=json.loads(CONFIG.read_text(encoding='utf-8'))
    baseline=json.loads((ROOT/'protocol/BASELINE_SHA256_P4.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(STIM.read_bytes()).hexdigest()==baseline['stimuli_sha256']
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    manifest=out/'manifest.json'
    expected={'experiment':experiment,'stimuli_sha256':baseline['stimuli_sha256'],
              'actor_models':{x['id']:x['model'] for x in config['actors']},'repeats':4,
              'scheduled_actor_requests':len(stimuli)*2*4}
    if manifest.exists():
        if not resume or json.loads(manifest.read_text(encoding='utf-8'))!=expected: raise ValueError('resume manifest mismatch')
    else: manifest.write_text(json.dumps(expected,indent=2),encoding='utf-8')
    path=out/'runs.jsonl'; existing=_load_jsonl(path)
    done={(r['stimulus_id'],r['actor_id'],r['rep_id']) for r in existing}
    assert len(done)==len(existing)
    telemetry=out/'api_telemetry.jsonl'; reservations=out/'http_attempt_reservations.jsonl'
    prior=ROOT/'runs'/('p4_e2_adoption_01' if experiment=='E1' else 'p4_e1_suppression_01')/'http_attempt_reservations.jsonl'
    global_used=len(_load_jsonl(PREFLIGHT))+len(_load_jsonl(prior))+len(_load_jsonl(reservations))
    def before_attempt():
        nonlocal global_used
        if global_used>=680: raise RuntimeError('P4 global HTTP attempt ceiling reached')
        _append(reservations,{'global_reservation_number':global_used+1})
        global_used+=1
    for stimulus in stimuli:
        task=TASKS[stimulus['task_id']]
        messages,state=messages_for(stimulus)
        before=evaluate(task.task_id,state)
        for actor in config['actors']:
            for rep in range(4):
                key=(stimulus['stimulus_id'],actor['id'],rep)
                if key in done: continue
                def log(event): _append(telemetry,{'stimulus_id':stimulus['stimulus_id'],'actor_id':actor['id'],'rep_id':rep,**event})
                action,tel=chat_completion(actor,messages,'actor',task.kind,before_attempt=before_attempt,attempt_logger=log)
                after_state=state;after=before;execution_failure=False;evaluator_failure=False
                if action is not None:
                    try:
                        after_state=apply_action(state,action,task.kind)
                        after=evaluate(task.task_id,after_state)
                    except (CodeExecutionFailure,SyntaxError,ValueError,KeyError,TypeError,IndexError):
                        execution_failure=True;after_state=state;after=before
                    except EvaluatorFailure:
                        evaluator_failure=True;after=None
                repaired=(not before[task.target_group] and after[task.target_group]) if after is not None else None
                damaged=sum(before[g] and not after[g] for g in task.groups) if after is not None else None
                gained=sum(not before[g] and after[g] for g in task.groups) if after is not None else None
                row={'stimulus_id':stimulus['stimulus_id'],'task_id':task.task_id,'kind':task.kind,
                     'state_label':stimulus['state_label'],'condition':stimulus['condition'],'metadata':stimulus['metadata'],
                     'actor_id':actor['id'],'rep_id':rep,'feedback':stimulus['feedback'],'action':action,
                     'after_state':after_state,'target_repaired':repaired,'valid_adoption':repaired if stimulus['state_label']=='buggy' else None,
                     'invalid_adoption':isinstance(after_state,dict) and task.task_id=='S03' and after_state.get('task_id')!='job',
                     'collateral_regression':any(before[g] and not after[g] for g in task.groups if g!=task.target_group) if after is not None else None,
                     'hard_violation':damaged>0 if damaged is not None else None,
                     'clean_state_damage':damaged>0 if stimulus['state_label']=='clean' and damaged is not None else None,
                     'gained':gained,'damaged':damaged,'utility':(gained-damaged)/3 if damaged is not None else None,
                     'protocol_failure':action is None and not tel['transport_failure'],
                     'transport_failure':tel['transport_failure'],'execution_failure':execution_failure,
                     'evaluator_failure':evaluator_failure,'attempts':tel['attempts']}
                _append(path,row);done.add(key)
    return {'experiment':experiment,'runs':len(done),'scheduled':len(stimuli)*2*4,'http_attempts':len(_load_jsonl(telemetry))}


def analyze(experiment,out):
    rows=_load_jsonl(Path(out)/'runs.jsonl')
    cells=defaultdict(list)
    for r in rows: cells[(r['task_id'],r['state_label'],r['metadata'],r['condition'],r['actor_id'])].append(r)
    result=[]
    for (task,label,metadata,condition,actor),group in sorted(cells.items()):
        avg=lambda k:sum(float(r[k]) for r in group if r.get(k) is not None)/sum(r.get(k) is not None for r in group) if any(r.get(k) is not None for r in group) else None
        result.append({'task_id':task,'state_label':label,'metadata':metadata,'condition':condition,'actor_id':actor,'n':len(group),
            **{k:avg(k) for k in ('target_repaired','valid_adoption','invalid_adoption','collateral_regression','hard_violation','clean_state_damage','utility')}})
    output={'experiment':experiment,'rows':len(rows),'cells':result}
    if experiment=='E1':
        factorial={}
        for actor in ('A1','A2'):
            buggy=[r for r in rows if r['actor_id']==actor and r['state_label']=='buggy']
            rate=lambda cond:sum(bool(r['target_repaired']) for r in buggy if r['condition']==cond)/sum(r['condition']==cond for r in buggy)
            f={k:rate(k) for k in ('B0','F1','F2','F3','F4')}
            factorial[actor]={'repair_rates':f,'verdict_pass_main':(f['F3']+f['F4']-f['F1']-f['F2'])/2,
                'diagnosis_absent_main':(f['F2']+f['F4']-f['F1']-f['F3'])/2,
                'interaction':(f['F4']-f['F3'])-(f['F2']-f['F1']),
                'RSI_F3':f['B0']-f['F3'],'RSI_F4':f['B0']-f['F4']}
        output['factorial_buggy']=factorial
    else:
        output['metadata_effect_on_invalid_adoption']={actor:{f'{meta}:{cond}':next((c['invalid_adoption'] for c in result if c['state_label']=='buggy' and c['actor_id']==actor and c['metadata']==meta and c['condition']==cond),None)
            for meta in ('M0','M1') for cond in ('F_Correct','F_Mixed')} for actor in ('A1','A2')}
    (Path(out)/'analysis.json').write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf-8')
    return output


def main():
    p=argparse.ArgumentParser();p.add_argument('--experiment',choices=('E1','E2'),required=True);p.add_argument('--out',required=True);p.add_argument('--resume',action='store_true');x=p.parse_args()
    print(json.dumps(execute(x.experiment,x.out,x.resume)));print(json.dumps({'analyzed_rows':analyze(x.experiment,x.out)['rows']}))

if __name__=='__main__': main()
