"""Build a candidate offline replication package without model calls."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'VAC-Lab-Replication'
SECRET = re.compile(rb'(?:sk-proj-[A-Za-z0-9_-]{30,}|sk-[A-Za-z0-9_-]{30,}|Bearer\s+[A-Za-z0-9_-]{30,})', re.I)


def copy(src: Path, dest: Path):
    if not src.is_file():
        raise FileNotFoundError(src)
    data = src.read_bytes()
    if SECRET.search(data):
        raise ValueError(f'Potential credential in {src.relative_to(ROOT)}')
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def build():
    p=PACKAGE
    for name in ('environment','protocols','task_suite','stimuli','models','evaluators','raw_data','analysis','figure_scripts','canonical_metrics','audit','manuscript'):
        (p/name).mkdir(parents=True,exist_ok=True)
    for src in sorted((ROOT/'runs').rglob('*')):
        if src.is_file() and src.suffix in ('.json','.jsonl','.csv'):
            copy(src,p/'raw_data'/src.relative_to(ROOT))
    for src in sorted((ROOT/'smoke_run').rglob('*')):
        if src.is_file(): copy(src,p/'raw_data'/src.relative_to(ROOT))
    for name in ('P5_PREDICTION_MODEL.json','POLICY_FREEZE_SHA256.json','P5_POLICY_EVALUATION.json'):
        copy(ROOT/'protocol'/name,p/'raw_data/protocol'/name)
    for src in (ROOT/'protocol').iterdir():
        if src.is_file() and src.name not in ('P6_CANONICAL_METRICS.json','REPLICATION_SHA256.json'):
            copy(src,p/'protocols'/src.name)
    for src in (ROOT/'vaclab').glob('*.py'):
        if src.name.startswith(('tasks','p5_tasks')): dest=p/'task_suite'/src.name
        elif src.name.startswith(('models','prompts')): dest=p/'models'/src.name
        elif src.name.startswith(('evaluate','worker','windows_sandbox')): dest=p/'evaluators'/src.name
        else: dest=p/'analysis'/src.name
        copy(src,dest)
        copy(src,p/'vaclab'/src.name)
    for src in (ROOT/'examples').glob('*.json'):
        copy(src,p/'environment'/src.name)
    for src in (ROOT/'protocol').glob('*STIMULI*'):
        if src.is_file(): copy(src,p/'stimuli'/src.name)
    for src in (ROOT/'protocol').glob('*stimuli*'):
        if src.is_file(): copy(src,p/'stimuli'/src.name)
    copy(ROOT/'protocol/P6_CANONICAL_METRICS.json',p/'canonical_metrics/P6_CANONICAL_METRICS.json')
    for name in ('CANONICAL_METRICS_ORIGINAL.json','CANONICAL_METRICS_AUDITED.json'):
        copy(ROOT/'protocol'/name,p/'canonical_metrics'/name)
    copy(ROOT/'vaclab/p6_figures.py',p/'figure_scripts/p6_figures.py')
    for src in (ROOT/'manuscript').rglob('*'):
        if (src.is_file() and src.name != 'ACR_R2_MANUSCRIPT_v0.3.pdf'
                and not src.name.startswith(('fig3_preview','_probe'))):
            copy(src,p/'manuscript'/src.relative_to(ROOT/'manuscript'))
    compiler = shutil.which('tectonic')
    if compiler is None:
        raise RuntimeError('Tectonic is required to package the current v0.3 PDF')
    built = subprocess.run(
        [compiler, '-o', str(p/'manuscript'), 'ACR_R2_MANUSCRIPT_v0.3.tex'],
        cwd=ROOT/'manuscript', capture_output=True, text=True,
        encoding='utf-8', errors='replace', timeout=180)
    if built.returncode:
        raise RuntimeError(built.stdout[-3000:]+built.stderr[-3000:])
    if (p/'manuscript/ACR_R2_MANUSCRIPT_v0.3.pdf').stat().st_size < 100000:
        raise AssertionError('Packaged PDF is unexpectedly small')
    (p/'README.md').write_text('''# VAC-Lab replication candidate\n\nThe offline path uses Python 3.11+ standard library and never imports or calls model adapters. From this directory run `python reanalysis.py`. It validates the canonical metrics, regenerates six SVG/PDF figures and eight CSV/LaTeX tables, and writes a local `audit/offline_reanalysis.json`. See `protocols/REPLICATION_GUIDE.md` for scope and the separate live path. This is a candidate package, not a public release.\n''',encoding='utf-8')
    (p/'LICENSE').write_text('Copyright and distribution license pending approval of the human rights holders. No public license grant is asserted by this draft package.\n',encoding='utf-8')
    (p/'CITATION.cff').write_text('cff-version: 1.2.0\nmessage: "Citation metadata are provisional; contact the research team before public citation."\ntitle: "VAC-Lab Replication Package"\ntype: software\nauthors:\n  - name: "VAC-Lab research collaboration (provisional)"\n',encoding='utf-8')
    (p/'reanalysis.py').write_text('''"""One-command, network-free regeneration from frozen raw JSONL."""\nimport hashlib\nimport json\nimport sys\nfrom pathlib import Path\nsys.dont_write_bytecode=True\nroot=Path(__file__).resolve().parent\nsys.path.insert(0,str(root/'analysis'))\nsys.path.insert(0,str(root/'figure_scripts'))\nimport p6_audit,p6_figures\nexpected=json.loads((root/'canonical_metrics/P6_CANONICAL_METRICS.json').read_text(encoding='utf-8'))\nactual=p6_audit.summarize(root/'raw_data')\nassert actual==expected, 'Canonical metrics differ from frozen raw data'\nfigures,tables=p6_figures.generate(root/'canonical_metrics/P6_CANONICAL_METRICS.json',root/'manuscript/figures',root/'manuscript/tables')\nresult={'canonical_exact_match':True,'figures':figures,'tables':tables,'api_calls':0}\n(root/'audit/offline_reanalysis.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\\n',encoding='utf-8')\nprint(json.dumps(result,sort_keys=True))\n''',encoding='utf-8')
    readme_path=p/'README.md'
    readme=readme_path.read_text(encoding='utf-8')
    readme=readme.replace('regenerates six SVG/PDF figures and eight CSV/LaTeX tables',
                          'regenerates six v0.1 and six v0.2 SVG/PDF figures, eight v0.1 table pairs, and nine v0.2 TeX tables')
    readme += '\nFor the v0.3 clean-room gate run python reanalysis_v03.py from this directory. It verifies the package SHA-256 inventory, replays all 3,408 frozen branches with original and predicate-isolated evaluation, regenerates seven v0.3 figure pairs and six v0.3 tables in audit/reproduction_work, checks exact source identity, and compiles the manuscript PDF with Tectonic. This offline command makes zero live model calls.\n'
    readme_path.write_text(readme,encoding='utf-8')
    runner_path=p/'reanalysis.py'
    runner=runner_path.read_text(encoding='utf-8')
    runner=runner.replace('import p6_audit,p6_figures\n',
                          'import p6_audit,p6_figures,p6_figures_v02,p6_tables_v02\n')
    runner=runner.replace("result={'canonical_exact_match':True,'figures':figures,'tables':tables,'api_calls':0}",
                          "figures_v02=p6_figures_v02.generate(root/'canonical_metrics/P6_CANONICAL_METRICS.json',root/'manuscript/figures_v02')\n"
                          "tables_v02=p6_tables_v02.generate(root/'canonical_metrics/P6_CANONICAL_METRICS.json',root/'manuscript/tables_v02')\n"
                          "result={'canonical_exact_match':True,'figures':figures,'tables':tables,'figures_v02':figures_v02,'tables_v02':tables_v02,'api_calls':0}")
    runner_path.write_text(runner,encoding='utf-8')
    (p/'reanalysis_v03.py').write_text(
        '"""Offline v0.3 clean-room reproduction; no model adapters are imported."""\n'
        'import json\nfrom pathlib import Path\n'
        'from vaclab.p6_reanalysis_v03 import reproduce\n'
        'print(json.dumps(reproduce(Path(__file__).resolve().parent), sort_keys=True))\n',
        encoding='utf-8')
    hashes={}
    for src in sorted(p.rglob('*')):
        if (src.is_file() and '__pycache__' not in src.parts and src.suffix!='.pyc'
                and src.relative_to(p).as_posix() not in ('audit/SHA256.json','audit/offline_reanalysis.json','audit/reproduction_v03.json')
                and 'reproduction_work' not in src.relative_to(p).parts):
            hashes[src.relative_to(p).as_posix()]=hashlib.sha256(src.read_bytes()).hexdigest()
    (p/'audit/SHA256.json').write_text(json.dumps(hashes,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    (ROOT/'protocol/REPLICATION_SHA256.json').write_text(json.dumps({'package_file_count':len(hashes),'files':hashes},sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'package':str(p),'file_count':len(hashes),'raw_bytes':sum(s.stat().st_size for s in (p/'raw_data').rglob('*') if s.is_file())}))


if __name__=='__main__': build()
