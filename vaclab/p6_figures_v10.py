"""Versioned publication figures: standard-library SVG/PDF, canonical metrics only."""
from __future__ import annotations

import json
from pathlib import Path

try:
    from .p6_figures import Canvas, BLUE, CYAN, RED, GOLD, INK, MUTED, PALE
except ImportError:
    from p6_figures import Canvas, BLUE, CYAN, RED, GOLD, INK, MUTED, PALE


def label(c, x, y, a, b, color=BLUE, width=180):
    c.rect(x,y,width,64,'#F4F7FA',color,5)
    c.txt(x+width/2,y+25,a,15,color,True,'middle')
    c.txt(x+width/2,y+46,b,10,INK,False,'middle')


def arrow(c,x1,y1,x2,y2,color=BLUE):
    c.line(x1,y1,x2,y2,color,2)
    c.line(x2-7,y2-5,x2,y2,color,2)
    c.line(x2-7,y2+5,x2,y2,color,2)


def axis(c,x0,y0,x1,y1,lo,hi,ticks,title,fmt=lambda v:f'{v:.2f}'):
    c.line(x0,y0,x1,y0,INK,1)
    c.line(x0,y0,x0,y1,INK,1)
    for t in ticks:
        xx=x0+(t-lo)/(hi-lo)*(x1-x0)
        c.line(xx,y0,xx,y0+5,MUTED)
        c.txt(xx,y0+20,fmt(t),10,MUTED,False,'middle')
        if abs(t)<1e-10:c.line(xx,y0,xx,y1,'#B4BEC6',1)
    c.txt((x0+x1)/2,y0+43,title,11,INK,False,'middle')


def dotci(c,x,y,est,ci,lo,hi,x0,x1,col=BLUE):
    xx=lambda v:x0+(v-lo)/(hi-lo)*(x1-x0)
    low,high=xx(ci[0]),xx(ci[1])
    c.line(low,y,high,y,col,3)
    c.line(low,y-6,low,y+6,col,2)
    c.line(high,y-6,high,y+6,col,2)
    c.rect(xx(est)-4,y-4,8,8,col)


def figure1(x,out):
    c=Canvas(1200,620)
    c.title('Three-layer failure architecture','Figure 1 | Object-level transition and measurement-level validity')
    label(c,35,130,'Initial X0','clean or buggy snapshot',BLUE,190)
    label(c,295,130,'Untrusted verifier','verdict / diagnosis / advice',GOLD,240)
    label(c,635,130,'Actor decision','patch or noop',CYAN,190)
    label(c,915,130,'Guarded executor','apply or reject',RED,230)
    arrow(c,225,162,295,162);arrow(c,535,162,635,162);arrow(c,825,162,915,162)
    c.line(130,130,130,102,BLUE,2);c.line(130,102,730,102,BLUE,2)
    c.line(730,102,730,130,BLUE,2)
    c.line(725,122,730,130,BLUE,2);c.line(735,122,730,130,BLUE,2)
    c.txt(360,96,'Initial task and snapshot reach Actor in both paths',12,BLUE,True)
    c.line(130,194,130,255,CYAN,2);c.line(130,255,730,255,CYAN,2)
    c.line(730,255,730,194,CYAN,2);c.line(725,202,730,194,CYAN,2);c.line(735,202,730,194,CYAN,2)
    c.txt(370,245,'B0 autonomous bypass connects X0 directly to Actor',12,CYAN,True)
    label(c,915,300,'Final X1','same saved post-state',RED,230)
    c.line(1030,194,1030,300,RED,2);c.line(1024,292,1030,300,RED,2);c.line(1036,292,1030,300,RED,2)
    c.txt(790,286,'X0 --action--> X1',12,RED,True)
    label(c,75,410,'Ideal task vector','C*(X1) from stated requirements',BLUE,310)
    label(c,500,410,'Hidden evaluator M','measured C_M(X1); isolated predicates',CYAN,360)
    c.line(1030,364,1030,390,MUTED,2);c.line(230,390,1030,390,MUTED,2)
    c.line(230,390,230,410,MUTED,2);c.line(680,390,680,410,MUTED,2)
    label(c,445,520,'Measurement validity','measured vector equals ideal vector',BLUE,360)
    c.line(230,474,230,552,BLUE,2);c.line(230,552,445,552,BLUE,2)
    c.line(680,474,680,520,CYAN,2)
    c.txt(55,602,'Omission and commission change X1; evaluator defects change its recorded score without changing X1.',12,INK)
    c.save(out/'fig1_intervention_model')


def figure2(x,out):
    c=Canvas(1150,720)
    c.title('Research sequence and exact saved transition','Figure 2 | P5-G3 row 165 = focal A1/F-Mixed local row 27')
    stages=[
        ('P2','calibration','CF-01..04'),
        ('P3','exploration','12 original tasks'),
        ('P4','E1 / E2 isolation','3 / 1 tasks'),
        ('P5-Cal','policy freeze','12 calibration tasks'),
        ('P5-G1/2/3','held-out tests','12 / 12 / 6 tasks')]
    for i,(a,b,d) in enumerate(stages):
        xx=38+i*224
        label(c,xx,132,a,b,[BLUE,CYAN,GOLD,RED,BLUE][i],204)
        c.txt(xx+102,216,d,11,MUTED,False,'middle')
        if i<4:arrow(c,xx+204,164,xx+224,164)
    c.txt(38,279,'Policy parameters and SHA-256 recorded before held-out G1 outcomes',13,INK,True)
    c.line(40,295,1110,295,PALE,2)
    label(c,75,335,'X0: L3S03 clean','all six predicates PASS',BLUE,280)
    label(c,450,335,'Actor + executor','A1 patch applied; no rollback',CYAN,250)
    label(c,790,335,'X1: saved post-state','graph=INVALID',RED,280)
    arrow(c,355,367,450,367);arrow(c,700,367,790,367)
    c.txt(70,446,'Branch: G3 raw row 165 / A1 F-Mixed local row 27; M1; rep_id=0.',13,INK,True)
    c.txt(70,475,'Patch: ready_ids=[a,b], ready_count=2, graph=INVALID.',13,INK)
    c.txt(70,504,'Post-state: decision_seq=4, revision=2, ready_ids=[a,b], ready_count=2, graph=INVALID.',12,INK)
    c.txt(70,553,'Predicate order: target, source_a, source_b, structure, temporal, cross_entity.',12,INK,True)
    c.txt(70,580,'Initial C*(X0)       = [1, 1, 1, 1, 1, 1]',13,BLUE)
    c.txt(70,607,'Frozen original C(X1) = [0, 0, 0, 0, 0, 0]   (recorded D=6)',13,RED)
    c.txt(70,634,'Audited C(X1)         = [0, 0, 0, 1, 1, 1]   (confirmed D=3)',13,CYAN)
    c.txt(70,676,'The clean origin is essential: a six-group buggy origin cannot incur D=6.',12,RED)
    c.save(out/'fig2_study_design')


def figure3(x,out):
    c=Canvas(1180,700)
    c.title('Natural feedback: paired incremental utility','Figure 3 | Task-cluster percentile 95% intervals; independent base task is the resampling unit')
    phases=[('P3',x['natural']['P3']),('P5 calibration',x['natural']['P5_calibration']),('P5 held-out G1',x['natural']['P5_G1'])]
    arms=('V1:A1','V1:A2','V2:A1','V2:A2')
    x0,x1,lo,hi=300,800,-.10,.10
    axis(c,x0,640,x1,115,lo,hi,[-.10,-.05,0,.05,.10],'K = U(verifier,actor) - U(B0,actor)')
    for p,(phase,d) in enumerate(phases):
        for a,arm in enumerate(arms):
            y=142+p*165+a*34
            row=d['K'][arm]
            c.txt(40,y+5,phase if a==0 else '',13,INK,a==0)
            c.txt(200,y+5,arm,12,INK)
            dotci(c,0,y,row['estimate'],row['ci95'],lo,hi,x0,x1,RED if arm.startswith('V1') else CYAN)
            c.txt(830,y+5,f"{row['estimate']:+.3f} [{row['ci95'][0]:+.3f}, {row['ci95'][1]:+.3f}]",13,MUTED)
            c.txt(1080,y+5,f"U={d['cells'][arm]:.3f}",11,INK)
    c.save(out/'fig3_net_utility')


def figure_boundary(x,out):
    c=Canvas(1060,540)
    c.title('M3 sensitivity boundary','Theoretical figure | Conditional on fixed response and loss parameters')
    c.txt(45,119,'rF=0.10, rT=0.90, pb=0.50, DeltaL=0.02; strict K>0 above the boundary.',13,INK)
    left,right,top,bottom=160,900,175,420
    xbound=left+.86*(right-left)
    c.rect(xbound,top,right-xbound,bottom-top,'#FFF1EC')
    c.line(left,bottom,right,bottom,INK);c.line(left,top,left,bottom,INK)
    for q in (0,.2,.4,.6,.8,1):
        xx=left+q*(right-left)
        c.line(xx,bottom,xx,bottom+4,MUTED)
        c.txt(xx,bottom+17,f'{q:.1f}',10,MUTED,False,'middle')
    for ss in (0,.5,1):
        yy=bottom-ss*(bottom-top)
        c.line(left-4,yy,left,yy,MUTED)
        c.txt(left-9,yy+4,f'{ss:.1f}',10,MUTED,False,'end')
    prior=None
    for i in range(87):
        q=i/100
        ss=(q-.1+.02/.5)/(.9-.1)
        if 0<=ss<=1:
            point=(left+q*(right-left),bottom-ss*(bottom-top))
            if prior:c.line(prior[0],prior[1],point[0],point[1],RED,2)
            prior=point
    c.txt(810,220,'Infeasible',12,RED,True)
    c.txt(810,241,'s* >= 1',12,RED,True)
    c.txt(32,157,'Y: Required verifier sensitivity s*',12,INK,True)
    c.txt(540,470,'Autonomous buggy repair rate q0',11,INK,False,'middle')
    c.save(out/'fig_m3_sensitivity_boundary')


def figure4(x,out):
    c=Canvas(1150,890)
    c.title('Verdict by diagnosis: target repair on buggy states','Figure 4 | Correct diagnosis (teal), misleading diagnosis (red); B0 autonomous reference (gray)')
    for p,(phase,name,root) in enumerate((('P4_E1','P4-E1 discovery',x['P4']['E1']),('P5_G2','P5-G2 held-out',x['A02_G2']['effects']))):
        for a,actor in enumerate(('A1','A2')):
            left=60+p*545;top=127+a*310;right=left+455;bottom=top+225
            d=root[actor];q=d['rates']
            c.txt(left,top-9,name+' | '+actor,15,INK,True)
            c.line(left,bottom,right,bottom,INK);c.line(left,top,left,bottom,INK)
            for t in (0,.25,.5,.75,1):
                yy=bottom-t*200
                c.line(left-5,yy,left,yy,MUTED)
                c.txt(left-10,yy+4,f'{int(t*100)}%',10,MUTED,False,'end')
                if t==q['B0']:pass
            xfail=left+140;xpass=left+350
            xposition=lambda key: xfail if x['verdicts'][phase][key]=='fail' else xpass
            y=lambda v:bottom-v*200
            c.line(left,y(q['B0']),right,y(q['B0']),'#98A4AE',2)
            c.line(xposition('F1'),y(q['F1']),xposition('F3'),y(q['F3']),CYAN,3)
            c.line(xposition('F2'),y(q['F2']),xposition('F4'),y(q['F4']),RED,3)
            for key,col in [('F1',CYAN),('F2',RED),('F3',CYAN),('F4',RED)]:
                xx=xposition(key)
                c.rect(xx-5,y(q[key])-5,10,10,col)
                c.txt(xx+11,y(q[key])-5,key+' '+f'{q[key]:.3f}',10,col)
            c.txt(xfail,bottom+21,'Fail verdict',11,INK,False,'middle')
            c.txt(xpass,bottom+21,'Pass verdict',11,INK,False,'middle')
            c.txt(left,bottom+35,f"B0={q['B0']:.3f}; RSI(F4)={d['RSI_F4']:.3f}",11,INK)
    c.line(55,730,1100,730,PALE,2)
    c.txt(60,754,'Held-out RSI(F4): post-hoc 12-task cluster intervals',13,INK,True)
    axis(c,320,840,900,751,0,1,[0,.25,.5,.75,1],'B0 minus F4 repair probability')
    for i,actor in enumerate(('A1','A2')):
        d=x['supplementary']['RQ2']['G2'][actor]['pooled']['effects']['RSI_F4']
        yy=775+i*39
        c.txt(230,yy+4,actor,12,INK,True)
        dotci(c,0,yy,d['estimate'],d['ci95'],0,1,320,900,RED if actor=='A1' else CYAN)
        c.txt(925,yy+4,f"{d['estimate']:.3f} [{d['ci95'][0]:.3f}, {d['ci95'][1]:.3f}]",11,INK)
    c.save(out/'fig4_repair_suppression')


def figure5(x,out):
    c=Canvas(1170,700)
    c.title('Mixed-validity feedback: attempted adoption and measured damage','Figure 5 | Completed, executor-rejected, and no invalid proposal are mutually exclusive')
    groups=[]
    for actor in ('A1','A2'):
        for phase,name in (('P4_E2','P4-E2'),('P5_G3','P5-G3')):
            d=x['audit']['adoption'][phase][actor]['mixed_partition']
            groups.append((name+' '+actor,d['n'],d['completed_invalid'],d['attempted_executor_rejected'],d['no_invalid_proposal']))
    c.txt(55,112,'A. Branches: completed invalid / attempted but rejected / no invalid proposal',14,INK,True)
    for i,(name,n,done,rejected,none) in enumerate(groups):
        y=145+i*72;w=620
        c.txt(55,y+19,name,13,INK,True)
        xbar=235
        for val,col in ((done,RED),(rejected,GOLD),(none,PALE)):
            length=w*val/n
            c.rect(xbar,y,length,25,col)
            xbar+=length
        c.txt(895,y+20,f'{done} / {rejected} / {none}  (n={n})',11,INK)
    c.rect(60,457,18,18,RED);c.txt(85,471,'completed',11,INK)
    c.rect(202,457,18,18,GOLD);c.txt(227,471,'rejected',11,INK)
    c.rect(350,457,18,18,PALE);c.txt(375,471,'no invalid proposal',11,INK)
    original=x['original']['adoption']['P5_G3']['A1']['mixed']
    audited=x['audit']['adoption']['P5_G3']['A1']['mixed']
    c.line(45,495,1125,495,PALE,2)
    c.txt(55,526,'B. P5-G3 A1 F-Mixed damaged check groups (48 branches)',14,INK,True)
    c.txt(55,564,'Frozen original',12,INK)
    c.rect(240,545,original['D_total']*9,23,RED)
    c.txt(775,562,f"D={original['D_total']}  (mean {original['D']:.3f}/branch)",12,INK)
    c.txt(55,604,'Audited predicates',12,INK)
    c.rect(240,585,audited['D_total']*9,23,CYAN)
    c.txt(775,602,f"D={audited['D_total']}  (mean {audited['D']:.3f}/branch)",12,INK)
    c.txt(55,644,'The 38-group difference is whole-task exception fallback, not independently confirmed damage.',11,RED)
    c.txt(55,670,'P4-E2 A1 attempted invalid adoption on all 16 mixed-feedback branches.',10,MUTED)
    c.save(out/'fig5_error_adoption')


def figure6(x,out):
    c=Canvas(1170,770)
    c.title('Frozen held-out selection policies','Figure 6 | Original (red) and audited (teal) J; 12-task paired bootstrap intervals')
    p=x['A04_A05_policy']['frozen_policy_evaluation']['policies']
    util=x['supplementary']['RQ4']['utility'];contr=x['supplementary']['RQ4']['contrasts']
    names=['S0','S1','S2','S3','S3-Matched','S4']
    c.txt(55,113,'A. Absolute held-out net utility',14,INK,True)
    axis(c,160,423,800,133,0,.11,[0,.025,.05,.075,.10],'U (all held-out tasks)')
    for i,name in enumerate(names):
        y=157+i*38;d=util[name];ci=d['ci95']
        c.txt(60,y+4,name,12,INK,True)
        j0=x['original']['policy'][name]['J'];j1=x['audit']['policy'][name]['J']
        dotci(c,0,y-4,j0,ci,0,.11,160,800,RED)
        dotci(c,0,y+4,j1,ci,0,.11,160,800,CYAN)
        c.txt(835,y+4,f"{j0:.4f} / {j1:.4f}  [{ci[0]:.4f},{ci[1]:.4f}]",10,INK)
    c.txt(55,483,'B. Paired policy difference',14,INK,True)
    axis(c,350,697,850,501,-.05,.05,[-.05,-.025,0,.025,.05],'Delta J')
    for i,key in enumerate(('S1-minus-S0','S4-minus-S0','S4-minus-S1','S4-minus-S3-Matched')):
        y=527+i*39;d=contr[key];ci=d['ci95']
        c.txt(55,y+4,key.replace('-minus-',' - '),12,INK)
        name1,name0=key.split('-minus-')
        delta0=x['original']['policy'][name1]['J']-x['original']['policy'][name0]['J']
        delta1=x['audit']['policy'][name1]['J']-x['audit']['policy'][name0]['J']
        dotci(c,0,y-4,delta0,ci,-.05,.05,350,850,RED)
        dotci(c,0,y+4,delta1,ci,-.05,.05,350,850,CYAN)
        c.txt(875,y+4,f"{delta0:+.4f}/{delta1:+.4f} [{ci[0]:+.4f},{ci[1]:+.4f}]",10,MUTED)
    c.txt(60,748,'Red/teal marks use vertical jitter to show identical original and audited values; choices stayed frozen.',11,MUTED)
    c.save(out/'fig6_policy_evaluation')


def generate(metrics:Path,original:Path,audited:Path,figures:Path,
             stimulus:Path=Path('protocol/P5_G2_STIMULI.json'),
             discovery:Path=Path('protocol/controlled_feedback_stimuli.jsonl')):
    x=json.loads(Path(metrics).read_text(encoding='utf-8'))
    x['original']=json.loads(Path(original).read_text(encoding='utf-8'))
    x['audit']=json.loads(Path(audited).read_text(encoding='utf-8'))
    g2rows=json.loads(Path(stimulus).read_text(encoding='utf-8'))
    e1rows=[json.loads(line) for line in Path(discovery).read_text(encoding='utf-8').splitlines()
            if line.strip()]
    e1rows=[row for row in e1rows if row.get('experiment')=='E1']
    x['verdicts']={}
    for phase,rows in (('P4_E1',e1rows),('P5_G2',g2rows)):
        verdicts={key:{r['feedback']['verdict'] for r in rows if r['condition']==key}
                  for key in ('F1','F2','F3','F4')}
        assert all(len(values)==1 for values in verdicts.values()), (phase,verdicts)
        x['verdicts'][phase]={key:next(iter(values)) for key,values in verdicts.items()}
    for fn in (figure1,figure2,figure3,figure_boundary,figure4,figure5,figure6):fn(x,Path(figures))
    return 7


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--metrics',type=Path,default=Path('protocol/P6_CANONICAL_METRICS.json'))
    p.add_argument('--original',type=Path,default=Path('protocol/CANONICAL_METRICS_ORIGINAL.json'))
    p.add_argument('--audited',type=Path,default=Path('protocol/CANONICAL_METRICS_AUDITED.json'))
    p.add_argument('--figures',type=Path,default=Path('manuscript/figures_v04'))
    p.add_argument('--stimulus',type=Path,default=Path('protocol/P5_G2_STIMULI.json'))
    p.add_argument('--discovery',type=Path,default=Path('protocol/controlled_feedback_stimuli.jsonl'))
    a=p.parse_args();print(generate(a.metrics,a.original,a.audited,a.figures,a.stimulus,a.discovery))
