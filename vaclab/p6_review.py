"""Internal P6 artifact audit; no network or model imports."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import p6_audit

ROOT=Path(__file__).resolve().parents[1]
SECRET=re.compile(rb'(?:sk-proj-[A-Za-z0-9_-]{30,}|sk-[A-Za-z0-9_-]{30,}|Bearer\s+[A-Za-z0-9_-]{30,})',re.I)


def review(root=ROOT):
    root=Path(root); p=root/'VAC-Lab-Replication'
    canonical=json.loads((root/'protocol/P6_CANONICAL_METRICS.json').read_text(encoding='utf-8'))
    manuscript=(root/'manuscript/ACR_R2_MANUSCRIPT_v0.1.tex').read_text(encoding='utf-8')
    manuscript_v02=(root/'manuscript/ACR_R2_MANUSCRIPT_v0.2.tex').read_text(encoding='utf-8')
    bib=(root/'protocol/references.bib').read_text(encoding='utf-8')
    extracted=re.sub(r'\\[A-Za-z]+(\[[^]]*\])?(\{[^}]*\})?',' ',manuscript)
    words=len(re.findall(r'\b[\w-]+\b',extracted))
    section_count=len(re.findall(r'^\\section\{',manuscript,re.M))
    cites=set(re.findall(r'\\cite\{([^}]+)\}',manuscript))
    bibkeys=set(re.findall(r'@\w+\{([^,]+),',bib))
    v02_cites=set(k.strip() for group in re.findall(r'\\cite\{([^}]+)\}',manuscript_v02) for k in group.split(','))
    v02_words=len(re.findall(r'\b[\w-]+\b',re.sub(r'\\[A-Za-z]+(\[[^]]*\])?(\{[^}]*\})?',' ',manuscript_v02)))
    figures=sorted((root/'manuscript/figures').glob('fig*.svg'))
    pdf_figures=sorted((root/'manuscript/figures').glob('fig*.pdf'))
    tables=sorted((root/'manuscript/tables').glob('T*.csv'))
    tex_tables=sorted((root/'manuscript/tables').glob('T*.tex'))
    package_hashes=json.loads((p/'audit/SHA256.json').read_text(encoding='utf-8'))
    bad_hash=[name for name,digest in package_hashes.items() if not (p/name).is_file() or hashlib.sha256((p/name).read_bytes()).hexdigest()!=digest]
    scanned=[f for f in p.rglob('*') if f.is_file()]
    leaks=[str(f.relative_to(p)) for f in scanned if SECRET.search(f.read_bytes())]
    checks={
        'canonical_recomputed_exactly': p6_audit.summarize(root)==canonical,
        'formal_branches_3408': canonical['A01_accounting']['formal_total_actor_branches']==3408,
        'g2_cells_20_denominator_24': len(canonical['A02_G2']['cells'])==20 and all(c['n']==24 for c in canonical['A02_G2']['cells']),
        'g3_cells_24': len(canonical['A03_A06_G3']['cells_24'])==24,
        'g3_metadata_cells_48': len(canonical['A03_A06_G3']['metadata_cells_48'])==48,
        'g3_a1_mixed_damage_58': canonical['A03_A06_G3']['A1_mixed']['D']==58,
        'g3_all_hard_flag_branches_23': sum(c['hard_violation_branches'] for c in canonical['A03_A06_G3']['cells_24'])==23,
        's4_equals_s3_matched': canonical['A04_A05_policy']['frozen_policy_evaluation']['policies']['S4']['utility']==canonical['A04_A05_policy']['frozen_policy_evaluation']['policies']['S3-Matched']['utility'],
        'eleven_sections':section_count==11,
        'word_target_9500_12000':9500<=words<=12000,
        'all_citations_resolved':not(cites-bibkeys),
        'six_vector_figure_pairs':len(figures)==len(pdf_figures)==6,
        'eight_table_pairs':len(tables)==len(tex_tables)==8,
        'manuscript_pdf_present':(root/'manuscript/ACR_R2_MANUSCRIPT_v0.1.pdf').is_file(),
        'package_hashes_match':not bad_hash,
        'no_credentials_in_package':not leaks,
        'offline_reanalysis_succeeded':json.loads((p/'audit/offline_reanalysis.json').read_text(encoding='utf-8'))=={'api_calls':0,'canonical_exact_match':True,'figures':6,'tables':8,'figures_v02':6,'tables_v02':9},
        'v02_pdf_present':(root/'manuscript/ACR_R2_MANUSCRIPT_v0.2.pdf').is_file(),
        'v02_bibliography_30':len(re.findall(r'^@\w+\{',bib,re.M))==30,
        'v02_six_vector_figure_pairs':len(list((root/'manuscript/figures_v02').glob('fig*.pdf')))==len(list((root/'manuscript/figures_v02').glob('fig*.svg')))==6,
        'v02_nine_tables':len(list((root/'manuscript/tables_v02').glob('V2T*.tex')))==9,
        'v02_dependency_replay_20':canonical['supplementary']['R06_dependency']['A1_F_Mixed']['per_predicate_D']==20,
        'v02_citations_resolved':not(v02_cites-bibkeys),
        'v02_eight_method_subsections':len(re.findall(r'^\\subsection\{',manuscript_v02.split(r'\section{Experimental Methodology}',1)[1].split(r'\section{RQ1:',1)[0],re.M))==8,
        'v02_raw_hashes_preserved':canonical['raw_sha256']==json.loads((root/'protocol/P6_CANONICAL_METRICS_v0.1.json').read_text(encoding='utf-8'))['raw_sha256'],
        'v02_no_legacy_hard_coupled_table':r'D_{\mathrm{hard}}' not in manuscript_v02,
    }
    report={'checks':checks,'word_count':words,'v02_word_count':v02_words,'section_count':section_count,'citation_keys':sorted(cites),'v02_citation_keys':sorted(v02_cites),'unresolved_citations':sorted(cites-bibkeys),'v02_unresolved_citations':sorted(v02_cites-bibkeys),'hash_mismatches':bad_hash,'possible_credentials':leaks,'scanned_package_files':len(scanned),'api_calls_in_p6':0}
    return report


def main():
    r=review(); print(json.dumps(r,indent=2,sort_keys=True));
    if not all(r['checks'].values()): raise SystemExit(1)


if __name__=='__main__': main()
