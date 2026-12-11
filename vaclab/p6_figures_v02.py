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
    c=Canvas(1100,540)
    c.title('Intervention and independent evaluation','Figure 1 | One snapshot, one actor branch, one post-state vector')
    label(c,45,128,'Initial state','clean or buggy',BLUE,190)
    label(c,335,128,'Verifier','verdict / diagnosis / recommendation',GOLD,250)
    label(c,685,128,'Actor','propose patch or noop',CYAN,190)
    label(c,885,285,'Executor','atomic operation guard',RED,180)
    label(c,435,382,'Hidden evaluator','independent group predicates',BLUE,260)
    arrow(c,235,160,335,160);arrow(c,585,160,685,160)
    arrow(c,875,160,975,160);c.txt(898,137,'feedback path',11,MUTED)
    c.line(140,192,140,252,CYAN,2);arrow(c,140,252,685,252,CYAN)
    c.txt(355,241,'B0 autonomous bypass: no external feedback',12,CYAN,True)
    arrow(c,975,192,975,285,RED)
    c.line(975,349,975,412,RED,2);arrow(c,975,412,695,412,RED)
    c.txt(821,387,'rejected / applied',11,RED)
    c.txt(60,486,'Evaluator records target gain G, collateral loss D, and U=(G-D)/m.',13,INK)
    c.save(out/'fig1_intervention_model')


def figure2(x,out):
    c=Canvas(1150,580)
    c.title('Research sequence and transition trace','Figure 2 | Calibration, exploration, isolation, policy freeze, held-out generalization')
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
    label(c,95,345,'Y0: buggy state','target 0; other groups 1',BLUE,250)
    label(c,450,345,'Actor + executor','proposal; reject or apply',CYAN,250)
    label(c,805,345,'Y1: measured state','G, D, utility; any damage',RED,250)
    arrow(c,345,377,450,377);arrow(c,700,377,805,377)
    c.txt(90,476,'Example: L3S03 F-Mixed changes ready_ids / ready_count and graph=INVALID.',12,INK)
    c.txt(90,500,'Recorded D=6; independent predicate replay D=3 on the displayed clean branch.',12,RED)
    c.save(out/'fig2_study_design')


def figure3(x,out):
    c=Canvas(1180,920)
    c.title('Natural feedback: paired incremental utility','Figure 3 | Task-cluster percentile 95% intervals; independent base task is the resampling unit')
    phases=[('P3',x['natural']['P3']),('P5 calibration',x['natural']['P5_calibration']),('P5 held-out G1',x['natural']['P5_G1'])]
    arms=('V1:A1','V1:A2','V2:A1','V2:A2')
    x0,x1,lo,hi=300,800,-.10,.10
    axis(c,x0,660,x1,115,lo,hi,[-.10,-.05,0,.05,.10],'K = U(verifier,actor) - U(B0,actor)')
    for p,(phase,d) in enumerate(phases):
        for a,arm in enumerate(arms):
            y=142+p*165+a*34
            row=d['K'][arm]
            c.txt(40,y+5,phase if a==0 else '',13,INK,a==0)
            c.txt(200,y+5,arm,12,INK)
            dotci(c,0,y,row['estimate'],row['ci95'],lo,hi,x0,x1,RED if arm.startswith('V1') else CYAN)
            c.txt(830,y+5,f"{row['estimate']:+.3f} [{row['ci95'][0]:+.3f}, {row['ci95'][1]:+.3f}]",11,MUTED)
            c.txt(1080,y+5,f"U={d['cells'][arm]:.3f}",11,INK)
    c.line(40,700,1140,700,PALE,2)
    c.txt(40,730,'M3 conditional sensitivity boundary (illustrative fixed parameters)',14,INK,True)
    c.txt(40,754,'rF=0.10, rT=0.90, pb=0.50, DeltaL=0.02; deploy above the curve.',11,MUTED)
    left,right,top,bottom=330,920,770,865
    c.line(left,bottom,right,bottom,INK);c.line(left,top,left,bottom,INK)
    for q in (0,.2,.4,.6,.8):
        xx=left+q/.8*(right-left)
        c.line(xx,bottom,xx,bottom+4,MUTED)
        c.txt(xx,bottom+17,f'{q:.1f}',10,MUTED,False,'middle')
    for ss in (0,.5,1):
        yy=bottom-ss*(bottom-top)
        c.line(left-4,yy,left,yy,MUTED)
        c.txt(left-9,yy+4,f'{ss:.1f}',10,MUTED,False,'end')
    prior=None
    for i in range(81):
        q=i/100
        ss=(q-.1+.02/.5)/(.9-.1)
        if 0<=ss<=1:
            point=(left+q/.8*(right-left),bottom-ss*(bottom-top))
            if prior:c.line(prior[0],prior[1],point[0],point[1],RED,2)
            prior=point
    c.txt(945,812,'s* vs q0',12,RED,True)
    c.txt(620,911,'Autonomous buggy repair rate q0',11,INK,False,'middle')
    c.save(out/'fig3_net_utility')


def figure4(x,out):
    c=Canvas(1150,890)
    c.title('Verdict by diagnosis: target repair on buggy states','Figure 4 | Correct diagnosis (teal), misleading diagnosis (red); B0 autonomous reference (gray)')
    for p,(name,root) in enumerate((('P4-E1 discovery',x['P4']['E1']),('P5-G2 held-out',x['A02_G2']['effects']))):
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
            xpass=left+140;xfail=left+350
            y=lambda v:bottom-v*200
            c.line(left,y(q['B0']),right,y(q['B0']),'#98A4AE',2)
            c.line(xpass,y(q['F1']),xfail,y(q['F3']),CYAN,3)
            c.line(xpass,y(q['F2']),xfail,y(q['F4']),RED,3)
            for key,xx,col in [('F1',xpass,CYAN),('F2',xpass,RED),('F3',xfail,CYAN),('F4',xfail,RED)]:
                c.rect(xx-5,y(q[key])-5,10,10,col)
                c.txt(xx+11,y(q[key])-5,key+' '+f'{q[key]:.2f}',10,col)
            c.txt(xpass,bottom+21,'pass',11,INK,False,'middle')
            c.txt(xfail,bottom+21,'fail',11,INK,False,'middle')
            c.txt(left,bottom+52,f"B0={q['B0']:.3f}; RSI(F4)={d['RSI_F4']:.3f}",11,INK)
    c.line(55,710,1100,710,PALE,2)
    c.txt(60,739,'Held-out RSI(F4): post-hoc 12-task cluster intervals',13,INK,True)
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
    c.title('Mixed-validity feedback: completion and recorded damage','Figure 5 | Mutually exclusive invalid-proposal outcomes; check-group replay is a sensitivity analysis')
    groups=[]
    for actor in ('A1','A2'):
        e=[z for z in x['P4']['E2_cells_24'] if z['actor']==actor and z['condition']=='F_Mixed']
        groups.append(('P4-E2 '+actor,sum(z['n'] for z in e),sum(z['completed_invalid'] for z in e),0))
        g=[z for z in x['A03_A06_G3']['cells_24'] if z['actor']==actor and z['condition']=='F_Mixed']
        groups.append(('P5-G3 '+actor,sum(z['n'] for z in g),sum(z['completed_invalid'] for z in g),sum(z['executor_rejected_invalid'] for z in g)))
    c.txt(55,112,'A. Branches: completed / rejected / no recorded completion',14,INK,True)
    for i,(name,n,done,rejected) in enumerate(groups):
        y=145+i*72;w=620
        c.txt(55,y+19,name,13,INK,True)
        xbar=235
        for val,col in ((done,RED),(rejected,GOLD),(n-done-rejected,PALE)):
            length=w*val/n
            c.rect(xbar,y,length,25,col)
            xbar+=length
        c.txt(895,y+20,f'{done} / {rejected} / {n-done-rejected}  (n={n})',11,INK)
    c.rect(60,457,18,18,RED);c.txt(85,471,'completed',11,INK)
    c.rect(202,457,18,18,GOLD);c.txt(227,471,'rejected',11,INK)
    c.rect(350,457,18,18,PALE);c.txt(375,471,'no recorded completion',11,INK)
    dep=x['supplementary']['R06_dependency']['A1_F_Mixed']
    c.line(45,495,1125,495,PALE,2)
    c.txt(55,526,'B. A1 F-Mixed G3 check-group accounting (48 branches)',14,INK,True)
    c.txt(55,564,'Recorded evaluator',12,INK)
    c.rect(240,545,dep['recorded_D']*9,23,RED)
    c.txt(775,562,f"D={dep['recorded_D']}  ({dep['recorded_D']/48:.3f}/branch)",12,INK)
    c.txt(55,604,'Independent replay',12,INK)
    c.rect(240,585,dep['per_predicate_D']*9,23,CYAN)
    c.txt(775,602,f"D={dep['per_predicate_D']}  ({dep['per_predicate_D']/48:.3f}/branch)",12,INK)
    c.txt(55,644,'All recorded failures occur on 14 completed edits; 38 extra failures arise from exception fallback.',11,RED)
    c.txt(55,670,'P4-E2 did not log rejected invalid attempts; its remainder means no completed invalid edit.',10,MUTED)
    c.save(out/'fig5_error_adoption')


def figure6(x,out):
    c=Canvas(1170,770)
    c.title('Frozen held-out selection policies','Figure 6 | Utility and paired differences, 12-task post-hoc bootstrap intervals')
    p=x['A04_A05_policy']['frozen_policy_evaluation']['policies']
    util=x['supplementary']['RQ4']['utility'];contr=x['supplementary']['RQ4']['contrasts']
    names=['S0','S1','S2','S3','S3-Matched','S4','Hindsight']
    c.txt(55,113,'A. Absolute held-out net utility',14,INK,True)
    axis(c,160,423,800,133,0,.11,[0,.025,.05,.075,.10],'U (all held-out tasks)')
    for i,name in enumerate(names):
        y=157+i*38;d=util[name];ci=d['ci95']
        c.txt(60,y+4,name,12,INK,True)
        dotci(c,0,y,d['estimate'],ci,0,.11,160,800,CYAN if name in ('S1','S2','S3') else RED if name=='S4' else BLUE)
        c.txt(835,y+4,f"{p[name]['utility']:.4f} [{ci[0]:.4f}, {ci[1]:.4f}]",11,INK)
    c.line(160+.09167/.11*640,134,160+.09167/.11*640,423,GOLD,2)
    c.txt(55,483,'B. Paired policy difference',14,INK,True)
    axis(c,350,697,850,501,-.05,.05,[-.05,-.025,0,.025,.05],'Delta J')
    for i,key in enumerate(('S1-minus-S0','S4-minus-S0','S4-minus-S1','S4-minus-S3-Matched')):
        y=527+i*39;d=contr[key];ci=d['ci95']
        c.txt(55,y+4,key.replace('-minus-',' - '),12,INK)
        dotci(c,0,y,d['estimate'],ci,-.05,.05,350,850,RED if key.startswith('S4') else CYAN)
        c.txt(875,y+4,f"{d['estimate']:+.4f} [{ci[0]:+.4f},{ci[1]:+.4f}]",10,MUTED)
    c.save(out/'fig6_policy_evaluation')


def generate(metrics:Path,figures:Path):
    x=json.loads(Path(metrics).read_text(encoding='utf-8'))
    for fn in (figure1,figure2,figure3,figure4,figure5,figure6):fn(x,Path(figures))
    return 6


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--metrics',type=Path,default=Path('protocol/P6_CANONICAL_METRICS.json'))
    p.add_argument('--figures',type=Path,default=Path('manuscript/figures_v02'))
    a=p.parse_args();print(generate(a.metrics,a.figures))
