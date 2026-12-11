"""Offline, deterministic P6 vector figures and paired CSV/LaTeX tables.

Only the canonical metrics JSON is read. No network or model imports occur.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
from pathlib import Path

BLUE = "#275D8C"
CYAN = "#2A9D8F"
RED = "#C65643"
GOLD = "#D99A29"
INK = "#22313F"
MUTED = "#596A79"
PALE = "#EDF2F6"


class Canvas:
    def __init__(self, width=900, height=500):
        self.w, self.h = width, height
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
                    '<rect width="100%" height="100%" fill="white"/>']
        self.pdf = []

    @staticmethod
    def rgb(color):
        return tuple(int(color[i:i+2], 16)/255 for i in (1, 3, 5))

    @staticmethod
    def pdftext(s):
        return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)').encode('latin-1', 'replace').decode('latin-1')

    def rect(self, x, y, w, h, fill=PALE, stroke=None, radius=0):
        st = f' stroke="{stroke}" stroke-width="1"' if stroke else ''
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"{st}/>')
        r, g, b = self.rgb(fill)
        self.pdf.append(f'{r:.4f} {g:.4f} {b:.4f} rg {x:.2f} {self.h-y-h:.2f} {w:.2f} {h:.2f} re f')
        if stroke:
            self.line(x,y,x+w,y,stroke); self.line(x+w,y,x+w,y+h,stroke)
            self.line(x+w,y+h,x,y+h,stroke); self.line(x,y+h,x,y,stroke)

    def line(self, x1,y1,x2,y2,color=MUTED,width=1):
        self.svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')
        r,g,b=self.rgb(color)
        self.pdf.append(f'{r:.4f} {g:.4f} {b:.4f} RG {width:.2f} w {x1:.2f} {self.h-y1:.2f} m {x2:.2f} {self.h-y2:.2f} l S')

    def txt(self,x,y,s,size=15,color=INK,bold=False,anchor='start'):
        s=str(s)
        self.svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{html.escape(s)}</text>')
        # Approximate centered and right alignment in the standalone PDF.
        xx=x-(len(s)*size*.27 if anchor=='middle' else len(s)*size*.54 if anchor=='end' else 0)
        r,g,b=self.rgb(color)
        self.pdf.append(f'{r:.4f} {g:.4f} {b:.4f} rg BT /F{2 if bold else 1} {size:.2f} Tf {xx:.2f} {self.h-y:.2f} Td ({self.pdftext(s)}) Tj ET')

    def title(self,title,sub):
        self.txt(42,43,title,23,INK,True)
        self.txt(42,70,sub,12,MUTED)
        self.line(42,83,self.w-42,83,PALE,2)

    def save(self,path):
        path.parent.mkdir(parents=True,exist_ok=True)
        path.with_suffix('.svg').write_text('\n'.join(self.svg+['</svg>'])+'\n',encoding='utf-8')
        stream=('\n'.join(self.pdf)+'\n').encode('latin-1','replace')
        objects=[b'<< /Type /Catalog /Pages 2 0 R >>',
                 b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
                 f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w} {self.h}] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>'.encode(),
                 b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
                 b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>',
                 b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'endstream']
        buf=bytearray(b'%PDF-1.4\n'); offsets=[0]
        for i,obj in enumerate(objects,1):
            offsets.append(len(buf)); buf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
        start=len(buf); buf+=f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'.encode()
        for off in offsets[1:]: buf+=f'{off:010d} 00000 n \n'.encode()
        buf+=f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
        path.with_suffix('.pdf').write_bytes(buf)


def fnum(v,n=4):
    return f'{v:.{n}f}' if isinstance(v,(int,float)) else str(v)


def plot1(x,out):
    c=Canvas(); c.title('Figure 1. State-revision intervention model','Feedback is an intervention; execution and measurement remain independent.')
    boxes=[('Initial state','clean / buggy',42,128),('Verifier','verdict  |  diagnosis  |  recommendation',235,128),('Actor','proposal / noop',475,128),('Executor','atomic guard',675,128)]
    for a,b,left,top in boxes:
        c.rect(left,top,175,100,PALE,BLUE,7); c.txt(left+87,top+35,a,17,BLUE,True,'middle'); c.txt(left+87,top+66,b,10,MUTED,False,'middle')
    for a,b in [(217,235),(410,475),(650,675)]: c.line(a,178,b,178,BLUE,2)
    c.line(762,228,762,287,BLUE,2); c.line(762,287,530,287,BLUE,2)
    c.rect(290,287,480,130,'#F1F8F6',CYAN,7)
    c.txt(530,324,'Constraint-vector transition',18,CYAN,True,'middle')
    c.txt(530,355,'G: repaired groups    D: damaged groups    U: net utility',14,INK,False,'middle')
    c.txt(530,385,'Attempted  ->  rejected  ->  completed adoption',12,MUTED,False,'middle')
    c.txt(48,458,'Check-group identities and raw branch records define every outcome.',12,MUTED)
    c.save(out/'fig1_intervention_model')


def plot2(x,out):
    c=Canvas(); c.title('Figure 2. Frozen empirical pipeline','Counts are completed Actor branches; calibration and mock runs are separated.')
    ledger=x['A01_accounting']; stages=[('P2','Calibration / protocol',sum(ledger[k]['actor_branches'] for k in ('P2_initial','P2_pilot_01','P2_pilot_02')),BLUE),('P3','Natural exploration',ledger['P3']['actor_branches'],CYAN),('P4','E1 + E2 mechanism',ledger['P4_E1']['actor_branches']+ledger['P4_E2']['actor_branches'],GOLD),('P5','Calibration + G1/G2/G3',sum(ledger[k]['actor_branches'] for k in ('P5_calibration','P5_G1','P5_G2','P5_G3')),RED)]
    for i,(name,desc,n,col) in enumerate(stages):
        left=42+i*216; c.rect(left,144,198,184,PALE,col,6); c.rect(left,144,198,9,col)
        c.txt(left+99,191,name,23,col,True,'middle'); c.txt(left+99,224,desc,12,INK,False,'middle'); c.txt(left+99,273,str(n)+' branches',17,INK,True,'middle')
        if i<3: c.line(left+198,235,left+216,235,MUTED,2)
    c.txt(43,387,'P3-P5 formal total: '+str(ledger['formal_total_actor_branches'])+' branches',16,INK,True)
    c.txt(43,422,'Mock-only branches: '+str(sum(ledger[k]['actor_branches'] for k in ('smoke_mock','mock_baseline','mock_gate2'))),12,MUTED)
    c.save(out/'fig2_study_design')


def plot3(x,out):
    c=Canvas(960,550); c.title('Figure 3. Natural-feedback net utility','Cell means U; text intervals for K use paired base-task cluster bootstrap (2,000 resamples).')
    phases=[('P3',x['natural']['P3']),('Calibration',x['natural']['P5_calibration']),('Held-out G1',x['natural']['P5_G1'])]
    colors={'B0':MUTED,'V1':RED,'V2':CYAN,'Oracle':BLUE}
    for p,(name,d) in enumerate(phases):
        left=38+p*307; c.txt(left+145,112,name,17,INK,True,'middle')
        c.line(left+10,310,left+295,310,INK)
        for j,arm in enumerate(('B0','V1','V2','Oracle')):
            val=(d['cells'][f'{arm}:A1']+d['cells'][f'{arm}:A2'])/2
            bx=left+20+j*66; bh=max(0,val)*860
            c.rect(bx,310-bh,42,bh,colors[arm]); c.txt(bx+21,331,arm,11,INK,False,'middle'); c.txt(bx+21,300-bh,fnum(val,3),10,MUTED,False,'middle')
        c.txt(left+8,377,'K(V1,A1) '+fnum(d['K']['V1:A1']['estimate']),11,RED)
        c.txt(left+8,398,'95% CI '+str([fnum(v) for v in d['K']['V1:A1']['ci95']]),10,MUTED)
        c.txt(left+8,425,'K(V2,A1) '+fnum(d['K']['V2:A1']['estimate']),11,CYAN)
        c.txt(left+8,446,'95% CI '+str([fnum(v) for v in d['K']['V2:A1']['ci95']]),10,MUTED)
        c.txt(left+8,478,'I12 '+fnum(d['I12']['estimate']),11,INK,True)
    c.save(out/'fig3_net_utility')


def plot4(x,out):
    c=Canvas(940,540); c.title('Figure 4. Repair suppression','Buggy-state repair rate under orthogonal verdict and diagnosis interventions.')
    for col,(phase,root) in enumerate((('P4-E1 discovery',x['P4']['E1']),('P5-G2 held-out',x['A02_G2']['effects']))):
        for row,actor in enumerate(('A1','A2')):
            left=45+col*448; top=125+row*190
            c.rect(left,top,415,170,PALE)
            c.txt(left+15,top+28,phase+'  '+actor,16,INK,True)
            d=root[actor]; rates=d['rates']
            for j,cond in enumerate(('F1','F2','F3','F4')):
                bx=left+17+j*98; c.rect(bx,top+115-rates[cond]*70,65,rates[cond]*70,[CYAN,RED,CYAN,RED][j]); c.txt(bx+32,top+135,cond,11,INK,False,'middle')
            c.txt(left+15,top+160,'RSI(F4) '+fnum(d['RSI_F4'])+'   interaction '+fnum(d['tau_VD']),11,INK)
    c.save(out/'fig4_repair_suppression')


def plot5(x,out):
    c=Canvas(990,820); c.title('Figure 5. Mixed-feedback propagation','Completed invalid adoption by phase, actor, metadata and complexity; G3 stages shown separately.')
    g=x['A03_A06_G3']; p4=x['P4']['E2_cells_24']
    c.txt(40,118,'P4-E2 discovery: completed invalid adoption (clean + buggy)',15,INK,True)
    for i,actor in enumerate(('A1','A2')):
        for j,meta in enumerate(('M0','M1')):
            subset=[a for a in p4 if a['actor']==actor and a['metadata']==meta and a['condition']=='F_Mixed']
            val=sum(a['completed_invalid'] for a in subset); y=139+(i*2+j)*39
            c.txt(46,y+18,actor+' '+meta,12,INK,True); c.rect(143,y,30*val+1,21,RED); c.txt(290,y+17,str(val)+' / '+str(sum(a['n'] for a in subset)),12,MUTED)
    c.line(40,315,950,315,PALE,2)
    c.txt(40,345,'P5-G3 held-out: F-Mixed attempted / rejected / completed (clean + buggy)',15,INK,True)
    for i,actor in enumerate(('A1','A2')):
        for j,level in enumerate(('L2','L3')):
            for k,meta in enumerate(('M0','M1')):
                subset=[a for a in g['metadata_cells_48'] if a['actor']==actor and a['level']==level and a['metadata']==meta and a['condition']=='F_Mixed']
                attempted=sum(a['attempted_invalid'] for a in subset)
                rejected=sum(a['executor_rejected_invalid'] for a in subset)
                completed=sum(a['completed_invalid'] for a in subset)
                y=370+(i*4+j*2+k)*48
                c.txt(46,y+18,actor+' '+level+' '+meta,12,INK,True)
                for h,(val,col) in enumerate(((attempted,BLUE),(rejected,GOLD),(completed,RED))):
                    xx=170+h*230;c.rect(xx,y,26*val+1,21,col);c.txt(xx+160,y+17,str(val),12,MUTED)
    c.txt(46,787,'Blue: attempted   Gold: executor rejected   Red: completed. Check-group damage is tabulated in T6.',11,MUTED)
    c.save(out/'fig5_error_adoption')


def plot6(x,out):
    c=Canvas(930,560); c.title('Figure 6. Held-out policy evaluation','Utility, regret, and hard-violation rate; same held-out G1 outcomes for every policy.')
    p=x['A04_A05_policy']['frozen_policy_evaluation']['policies']
    names=['S0','S1','S2','S3','S3-Matched','S4','Hindsight']
    for i,name in enumerate(names):
        y=115+i*58; d=p[name]; c.txt(42,y+18,name,13,INK,True)
        c.rect(178,y,550*d['utility']/.1,21,CYAN if name in ('S1','S2','S3') else BLUE if name=='Hindsight' else GOLD)
        c.txt(748,y+17,'U '+fnum(d['utility'])+'   regret '+fnum(d['regret'])+'   hard '+fnum(d['hard_violation']),11,INK)
    c.save(out/'fig6_policy_evaluation')


def table(out,name,headers,rows,caption):
    out.mkdir(parents=True,exist_ok=True)
    with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
    def esc(v): return str(v).replace('\\','\\textbackslash{}').replace('_','\\_').replace('%','\\%').replace('&','\\&')
    cols='l'*len(headers)
    lines=['\\begin{table}[htbp]','\\centering',f'\\caption{{{esc(caption)}}}',f'\\label{{tab:{name.lower()}}}','\\resizebox{\\linewidth}{!}{%',f'\\begin{{tabular}}{{{cols}}}','\\hline',' & '.join(map(esc,headers))+r' \\', '\\hline']
    lines+=[' & '.join(map(esc,row))+r' \\' for row in rows]
    lines+=['\\hline','\\end{tabular}}','\\end{table}']
    (out/(name+'.tex')).write_text('\n'.join(lines)+'\n',encoding='utf-8')


def tables(x,out):
    a=x['A01_accounting']; keys=['P3','P4_E1','P4_E2','P5_calibration','P5_G1','P5_G2','P5_G3']
    table(out,'T1',['Phase','Actor branches','Logged HTTP attempts','Verifier calls'],[[k,a[k]['actor_branches'],a[k]['logged_http_attempts'],a[k]['verifier_http_attempts']] for k in keys],'Phase ledger: completed branches and logged attempts')
    n=x['natural']; phases=['P3','P5_calibration','P5_G1']
    table(out,'T2',['Phase','B0 A1','V1 A1','V2 A1','B0 A2','V1 A2','V2 A2','I12'],[[p]+[fnum(n[p]['cells'][q]) for q in ('B0:A1','V1:A1','V2:A1','B0:A2','V1:A2','V2:A2')]+[fnum(n[p]['I12']['estimate'])] for p in phases],'Natural-feedback cell means and interaction')
    table(out,'T3',['Pair','K','CI lower','CI upper'],[[k,fnum(v['estimate']),fnum(v['ci95'][0]),fnum(v['ci95'][1])] for k,v in n['P5_G1']['K'].items()],'Held-out paired incremental utility and task-cluster confidence intervals')
    table(out,'T4',['Phase','Actor','B0','F1','F2','F3','F4','RSI F4','tau VD'],[[phase,actor]+[fnum(d['rates'][k]) for k in ('B0','F1','F2','F3','F4')]+[fnum(d['RSI_F4']),fnum(d['tau_VD'])] for phase,root in [('P4 E1',x['P4']['E1']),('P5 G2',x['A02_G2']['effects'])] for actor,d in root.items()],'Orthogonal suppression results')
    table(out,'T5',['Actor','State','Condition','n','Repair rate','Clean damage','Mean U'],[[d['actor'],d['state'],d['condition'],d['n'],fnum(d['repair_rate']),d['clean_damage_count'],fnum(d['utility'])] for d in x['A02_G2']['cells']],'G2 complete condition matrix')
    table(out,'T6',['Actor','Level','State','Condition','n','G','D','D hard','D coupled','U'],[[d['actor'],d['level'],d['state'],d['condition'],d['n'],d['G'],d['D'],d['D_hard_groups'],d['D_coupled_groups'],fnum(d['mean_utility'])] for d in x['A03_A06_G3']['cells_24']],'G3 complete check-group matrix')
    p=x['A04_A05_policy']['frozen_policy_evaluation']['policies']; names=['S0','S1','S2','S3','S3-Matched','S4','Hindsight']
    table(out,'T7',['Policy','U','Regret','Hard rate','Collateral rate'],[[k]+[fnum(p[k][q]) for q in ('utility','regret','hard_violation','collateral_regression')] for k in names],'Held-out policy outcomes')
    q=x['A04_A05_policy']; e=q['prediction_error']
    rows=[[k,fnum(d['MAE']),fnum(d['RMSE']),'prediction'] for k,d in e.items()]
    rows += [[k,'','',fnum(q[k]['heldout_utility'])] for k in ('eight_strata','four_strata')]
    table(out,'T8',['Model or selector','MAE','RMSE','Held-out U'],rows,'Prediction baselines and post-hoc stratum sensitivity')


def generate(metrics:Path,figures:Path,tables_dir:Path):
    x=json.loads(metrics.read_text(encoding='utf-8'))
    for fn in (plot1,plot2,plot3,plot4,plot5,plot6): fn(x,figures)
    tables(x,tables_dir)
    return 6,8


def generate_v02(metrics:Path,figures:Path):
    """Create versioned v0.2 publication figures without altering v0.1 assets."""
    try:
        from .p6_figures_v02 import generate as make
    except ImportError:
        from p6_figures_v02 import generate as make
    return make(metrics,figures)


def main():
    p=argparse.ArgumentParser();p.add_argument('--metrics',type=Path,default=Path('protocol/P6_CANONICAL_METRICS.json'));p.add_argument('--figures',type=Path,default=Path('manuscript/figures'));p.add_argument('--tables',type=Path,default=Path('manuscript/tables'))
    a=p.parse_args();print(generate(a.metrics,a.figures,a.tables))


if __name__=='__main__': main()
