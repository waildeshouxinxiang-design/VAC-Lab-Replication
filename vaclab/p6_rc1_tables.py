"""RC1 tables derived from saved dual-track metrics and the frozen policy file."""
from __future__ import annotations

import json
from pathlib import Path

from .p6_tables_v04 import generate as generate_base


def _estimate(d: dict) -> str:
    return f"{d['estimate']:+.4f} [{d['ci95'][0]:+.4f}, {d['ci95'][1]:+.4f}]"


def generate(original_path: Path, audited_path: Path, output: Path,
             provenance_path: Path, model_path: Path, p6_path: Path) -> int:
    count = generate_base(original_path, audited_path, output, provenance_path)
    original = json.loads(original_path.read_text(encoding="utf-8"))
    audited = json.loads(audited_path.read_text(encoding="utf-8"))
    p6 = json.loads(p6_path.read_text(encoding="utf-8"))
    model = json.loads(model_path.read_text(encoding="utf-8"))
    assert original["g3_paired"]["tasks"] == audited["g3_paired"]["tasks"]
    assert original["g3_paired"]["seed"] == audited["g3_paired"]["seed"] == 1729

    paired = [
        r"\begin{table}[htbp]\centering\scriptsize",
        r"\caption{P5-G3 paired contrasts with 2,000 base-task cluster bootstrap draws (seed 1729; six tasks). Original and audited tracks score identical actions and states. Adoption is action-level and therefore identical across tracks.}\label{tab:v4paired}",
        r"\begin{tabular}{lllll}\hline",
        r"Actor & Mixed minus & Outcome & Frozen original: estimate [95\% CI] & Audited: estimate [95\% CI]\\\hline",
    ]
    name = {"invalid_adoption": "Completed invalid adoption",
            "utility": "Net utility $U$",
            "damage_per_group": "Normalized damage $D/m$"}
    for actor in ("A1", "A2"):
        for ref in ("F_Correct", "B0"):
            for metric in ("invalid_adoption", "utility", "damage_per_group"):
                o = original["g3_paired"]["actors"][actor]["contrasts"][ref][metric]
                a = audited["g3_paired"]["actors"][actor]["contrasts"][ref][metric]
                paired.append(f"{actor} & {ref.replace('_', '-')} & {name[metric]} & "
                              f"{_estimate(o)} & {_estimate(a)}"+r"\\")
        if actor == "A1":
            paired.append(r"\hline")
    paired += [r"\hline\end{tabular}\end{table}", ""]
    (output/"V4_G3_Paired.tex").write_text("\n".join(paired), encoding="utf-8")

    task_rows = [
        r"\begin{table}[htbp]\centering\scriptsize",
        r"\caption{All six G3 base-task paired effects. Each slash separates frozen-original/audited scoring; completed invalid adoption is the same in both tracks. Full machine-readable A1 and A2 per-task effects are in the dual canonical JSONs.}\label{tab:v4pertask}",
        r"\resizebox{\linewidth}{!}{\begin{tabular}{lllllll}\hline",
        r"Task & Actor & $\Delta$ adopt & $\Delta U$ vs correct & $\Delta U$ vs $B_0$ & $\Delta(D/m)$ vs correct & $\Delta(D/m)$ vs $B_0$\\\hline",
    ]
    for task in audited["g3_paired"]["tasks"]:
        for actor in ("A1", "A2"):
            o = original["g3_paired"]["actors"][actor]["per_task"][task]
            a = audited["g3_paired"]["actors"][actor]["per_task"][task]
            def pair(ref: str, metric: str) -> str:
                return f"{o[ref][metric]:+.3f}/{a[ref][metric]:+.3f}"
            task_rows.append(
                f"{task} & {actor} & {a['F_Correct']['invalid_adoption']:+.3f} & "
                f"{pair('F_Correct','utility')} & {pair('B0','utility')} & "
                f"{pair('F_Correct','damage_per_group')} & {pair('B0','damage_per_group')}"
                +r"\\")
    task_rows += [r"\hline\end{tabular}}\end{table}", ""]
    (output/"V4_G3_PerTask.tex").write_text("\n".join(task_rows), encoding="utf-8")

    strata = [
        "A1:code:L2", "A1:code:L3", "A1:state:L2", "A1:state:L3",
        "A2:code:L2", "A2:code:L3", "A2:state:L2", "A2:state:L3",
    ]
    frozen = [
        r"\begin{table}[htbp]\centering\small",
        r"\caption{Exact eight-stratum frozen selection matrix transcribed from the SHA-256-verified P5 prediction model. S4 and S3-Matched select identically.}\label{tab:v4matrix}",
        r"\begin{tabular}{lllllll}\hline",
        r"Stratum & S0 & S1 & S2 & S3 & S3-Matched & S4\\\hline",
    ]
    for key in strata:
        decisions = [model["policies"][policy][key]
                     for policy in ("S0", "S1", "S2", "S3", "S3-Matched", "S4")]
        assert decisions[0] == "B0" and decisions[1:4] == ["V2"]*3
        assert decisions[4] == decisions[5]
        frozen.append(key.replace(":", "/")+" & "+" & ".join(decisions)+r"\\")
    frozen += [r"\hline\end{tabular}\end{table}", ""]
    (output/"V4_FrozenMatrix.tex").write_text("\n".join(frozen), encoding="utf-8")

    g2a1 = p6["supplementary"]["RQ2"]["G2"]["A1"]["pooled"]["effects"]["tau_D"]
    g2a2 = p6["supplementary"]["RQ2"]["G2"]["A2"]["pooled"]["effects"]["tau_D"]
    adoption = audited["g3_paired"]["actors"]["A1"]["contrasts"]["F_Correct"]["invalid_adoption"]
    utility = audited["g3_paired"]["actors"]["A1"]["contrasts"]["F_Correct"]["utility"]
    interaction = p6["natural"]["P3"]["I12"]
    policy = p6["supplementary"]["RQ4"]["contrasts"]["S4-minus-S1"]
    trace = [
        r"\begin{landscape}\begin{table}[p]\centering\footnotesize",
        r"\caption{Hypothesis evolution. H-R2 hypotheses preceded P3; H-G mechanisms were specified after P3 and before their held-out P5 tests. Intervals are task-cluster bootstrap unless marked descriptive or post-hoc. This table maps historical intent rather than claiming all seven were preregistered together.}\label{tab:v4hypotheses}",
        r"\begin{tabular}{>{\raggedright\arraybackslash}p{1.5cm}>{\raggedright\arraybackslash}p{4.6cm}>{\raggedright\arraybackslash}p{2.2cm}>{\raggedright\arraybackslash}p{3.2cm}>{\raggedright\arraybackslash}p{4.8cm}>{\raggedright\arraybackslash}p{3.0cm}}\hline",
        r"ID & Frozen statement & Test & Primary estimand & Estimate [95\% CI] & Disposition\\\hline",
        f"H-R2.1 & Global verifier--Actor rank reversal & P3, G1 & $I_{{12}}$ & {_estimate(interaction)}; G1 $-0.0073$ $[-0.0156,0]$ & Unsupported"+r"\\",
        r"H-R2.2 & Decompose downstream utility into target repair and collateral loss & P3 & $\Delta G/m-\Delta D/m$ & D1: $-0.0312-0.0139=-0.0451$ (descriptive) & Decomposition retained\\",
        f"H-R2.3 & Calibration-based selection reduces held-out regret & P5-Cal, G1 & $J(S4)-J(S1)$ & {_estimate(policy)} (post-hoc CI) & No selector advantage"+r"\\",
        f"H-G1 & Defect-absent diagnosis and pass verdict induce suppression & E1, G2 & A1 $\\tau_D$; RSI$_{{F4}}$ & {_estimate(g2a1)}; RSI $+0.7083$ & A1 replicated"+r"\\",
        f"H-G2 & Mixed-validity feedback induces invalid adoption and damage & E2, G3 & A1 adoption; audited $\\Delta U$ & {_estimate(adoption)}; {_estimate(utility)} & Supported on held-out state tasks"+r"\\",
        f"H-G3 & Actor feedback response structure replicates out of sample & E1, G2 & A1/A2 $\\tau_D$ & {_estimate(g2a1)} / {_estimate(g2a2)} & Actor-specific partial replication"+r"\\",
        r"H-G4 & Predict deployment utility on new tasks & P5-Cal, G1 & M3 MAE vs zero baseline & $0.0171$ vs $0.0171$ (no CI) & No advantage\\",
        r"\hline\end{tabular}\end{table}\end{landscape}",
        "",
    ]
    (output/"V4_Hypotheses.tex").write_text("\n".join(trace), encoding="utf-8")
    return count+4


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(generate(
        root/"protocol/CANONICAL_METRICS_ORIGINAL.json",
        root/"protocol/CANONICAL_METRICS_AUDITED.json",
        root/"manuscript/tables_v04",
        root/"protocol/POLICY_FREEZE_PROVENANCE.md",
        root/"protocol/P5_PREDICTION_MODEL.json",
        root/"protocol/P6_CANONICAL_METRICS.json"))
