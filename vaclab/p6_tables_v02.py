"""Versioned manuscript tables from canonical offline metrics."""
from __future__ import annotations
import json
from pathlib import Path
try:
    from .p6_figures import table
except ImportError:
    from p6_figures import table

def fmt(x):return f'{x:.4f}'

def generate(metrics:Path,out:Path):
    x=json.loads(Path(metrics).read_text(encoding='utf-8'))
    s=x['supplementary']
    table(out,'V2T1',['Parameter','V1','A1','V2','A2'],[
      ['Provider','OpenAI','OpenAI','DeepSeek','DeepSeek'],
      ['Model','gpt-5.4-mini-2026-03-17','gpt-5.4-mini-2026-03-17','deepseek-flash','deepseek-flash'],
      ['Endpoint','api.openai.com/v1','api.openai.com/v1','api.deepseek.com','api.deepseek.com'],
      ['API key env','OPENAI_API_KEY','OPENAI_API_KEY','DEEPSEEK_API_KEY','DEEPSEEK_API_KEY'],
      ['Temperature','0.2','0.2','0.2','0.2'],
      ['Response format','json_object','json_object','json_object','json_object'],
      ['Reasoning/thinking','none','none','disabled','disabled'],
      ['Max output tokens','1200','1800','1200','1800'],
      ['Timeout / attempts','60 s / 2','60 s / 2','60 s / 2','60 s / 2'],
      ['USD / million input','0.75','0.75','0.30','0.30'],
      ['USD / million output','4.50','4.50','1.20','1.20'],
      ['Service tier','default','default','N/A','N/A']],
      'Frozen P3--P5 model configuration; B0 uses the actor without a verifier, and Oracle is deterministic. P2 Batch 01 is calibration only.')
    table(out,'V2T2',['Phase / split','Exact task IDs','Tasks','Snapshots','Groups'],[
      ['P3 original code','C01 C02 C03 C04 C05 C06','6','12','3'],
      ['P3 original state','S01 S02 S03 S04 S05 S06','6','12','3'],
      ['P5 calibration L2','L2C01 C02 C03; L2S01 S02 S03','6','12','5'],
      ['P5 calibration L3','L3C01 C02 C03; L3S01 S02 S04','6','12','6'],
      ['P5 held-out L2','L2C04 C05 C06; L2S04 S05 S06','6','12','5'],
      ['P5 held-out L3','L3C04 C05 C06; L3S03 S05 S06','6','12','6']],
      'All 36 base tasks and 72 clean/buggy snapshots. IDs after semicolons retain the row prefix.')
    perf=s['static_verifier_performance']
    rows=[]
    for phase in ('P3','P5_calibration','P5_G1'):
      for v in ('V1','V2'):
        d=perf[phase][v]
        rows.append([phase,v,d['n'],fmt(d['accuracy']),fmt(d['buggy_sensitivity']),fmt(d['clean_specificity']),fmt(d['false_negative_rate']),fmt(d['false_positive_rate']),d['downstream_false_negative_actor_branches']])
    table(out,'V2T3',['Phase','Verifier','n','Accuracy','Buggy sens.','Clean spec.','FN rate','FP rate','FN actor branches'],rows,
      'Static verifier verdict performance. Rates use 24 buggy and 24 clean feedback records per verifier and phase.')
    rows=[]
    for phase in ('P3','P5_calibration','P5_G1'):
      d=x['natural'][phase]
      for arm in ('V1:A1','V1:A2','V2:A1','V2:A2'):
        k=d['K'][arm]
        rows.append([phase,arm,fmt(d['cells'][arm]),fmt(k['estimate']),f"[{fmt(k['ci95'][0])}, {fmt(k['ci95'][1])}]"])
    table(out,'V2T4',['Phase','Pair','Absolute U','Paired K','95% task CI'],rows,
      'Natural-feedback downstream utility; K is relative to the same actor under B0.')
    rows=[]
    for phase,ds in [('P4-E1',x['P4']['E1']),('P5-G2',x['A02_G2']['effects'])]:
      for actor in ('A1','A2'):
        d=ds[actor]
        rows.append([phase,actor]+[fmt(d['rates'][z]) for z in ('B0','F1','F2','F3','F4')]+[fmt(d['RSI_F4']),fmt(d['tau_VD'])])
    table(out,'V2T5',['Phase','Actor','B0','F1','F2','F3','F4','RSI F4','VxD'],rows,
      'Buggy target repair probability: F1--F4 are the two-by-two verdict and diagnosis conditions. Clean-state target repair is N/A.')
    dep=s['R06_dependency']['A1_F_Mixed']
    table(out,'V2T6',['Cell','Branches','Completed invalid','Recorded D','Independent D','Recorded mean U','Replay mean U'],[
      ['P5-G3 A1 F-Mixed',dep['n'],dep['completed_invalid'],dep['recorded_D'],dep['per_predicate_D'],fmt(dep['recorded_mean_U']),fmt(dep['per_predicate_mean_U'])]],
      'G3 A1 mixed-feedback audit. Independent D is per-predicate replay on the same post-states; it is not a new experiment.')
    pol=x['A04_A05_policy']['frozen_policy_evaluation']['policies']
    table(out,'V2T7',['Policy','Held-out U','95% task CI','Regret','Hard branch rate'],[
      [n,fmt(pol[n]['utility']),f"[{fmt(s['RQ4']['utility'][n]['ci95'][0])}, {fmt(s['RQ4']['utility'][n]['ci95'][1])}]",fmt(pol[n]['regret']),fmt(pol[n]['hard_violation'])]
      for n in ('S0','S1','S2','S3','S3-Matched','S4','Hindsight')],
      'Frozen policy comparison; Hindsight is an unattainable per-task oracle ceiling. Intervals are post-hoc 12-task cluster bootstrap.')
    rows=[]
    for phase in ('P3','P4_E1','P4_E2','P5_calibration','P5_G1','P5_G2','P5_G3'):
      z=s['revision_taxonomy'][phase]
      # Taxonomy field names are resolved below from canonical schema.
      b=z['states']['buggy'];cl=z['states']['clean']
      rows.append([phase,b['evaluable_rows'],b['outcomes']['full_success'],b['outcomes']['repair_with_regression'],b['outcomes']['unresolved_defect'],b['outcomes']['degraded_state'],cl['outcomes']['preservation'],cl['outcomes']['clean_state_damage']])
    table(out,'V2T8',['Phase','Buggy n','Full','Repair + reg.','Unresolved','Degraded','Clean preserved','Clean damage'],rows,
      'Four-state buggy and two-state clean revision outcomes, counted at branch level.')
    (out/'V2T9.tex').write_text(r'''\noindent\textbf{Calibration findings (P2).}\par
\begin{center}\small\begin{tabular}{lll}\hline
ID & Observation & Measurement response\\\hline
CF-01 & Prompt anchoring & Blind, neutral prompts\\
CF-02 & Requirement/check mismatch & Semantic reconciliation\\
CF-03 & Payload drift & Structured-action validation\\
CF-04 & Evaluator blind spot & Replay: B0:A1 $U$ +0.0833 to -0.0833\\\hline
\end{tabular}\end{center}
''',encoding='utf-8')
    for name in ('V2T4','V2T5','V2T7'):
      path=out/(name+'.tex')
      data=path.read_text(encoding='utf-8')
      data=data.replace(r'\resizebox{\linewidth}{!}{%',r'\small')
      data=data.replace(r'\end{tabular}}',r'\end{tabular}')
      path.write_text(data,encoding='utf-8')
    return 9

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--metrics',type=Path,default=Path('protocol/P6_CANONICAL_METRICS.json'))
    p.add_argument('--out',type=Path,default=Path('manuscript/tables_v02'))
    a=p.parse_args();print(generate(a.metrics,a.out))
