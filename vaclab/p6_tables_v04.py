"""Generate v0.4-RC1 LaTeX tables solely from the versioned audit metrics."""
from __future__ import annotations

import json
from pathlib import Path

EFFECTS = ("tau_V", "tau_D", "tau_VD", "RSI_F3", "RSI_F4")


def fmt(value):
    return f"{value:+.3f}"


def generate(original_path: Path, audited_path: Path, directory: Path,
             provenance_path: Path = Path("protocol/POLICY_FREEZE_PROVENANCE.md")):
    original = json.loads(original_path.read_text(encoding="utf-8"))
    audited = json.loads(audited_path.read_text(encoding="utf-8"))
    directory.mkdir(parents=True, exist_ok=True)
    rows = []
    for phase, actor, variant in (
        ("P4_E1", "A1", None), ("P4_E1", "A2", None),
        ("P5_G2", "A1", None), ("P5_G2", "A2", None),
        ("P5_G2", "A1", 0), ("P5_G2", "A1", 1),
        ("P5_G2", "A2", 0), ("P5_G2", "A2", 1),
    ):
        data = audited["factorial"][phase][actor]
        if variant is not None:
            data = data[f"wording_variant_{variant}"]
        name = ("E1" if phase == "P4_E1" else "G2") + f" {actor}"
        if variant is not None:
            name += f" W{variant}"
        columns = []
        for effect in EFFECTS:
            d = data["effects"][effect]
            columns.append(
                r"\shortstack{"+fmt(d["estimate"])+r"\\{}["+
                ",".join(fmt(v) for v in d["ci95"])+r"]\\IQR "+
                ",".join(fmt(v) for v in d["task_iqr"])+r"\\R "+
                ",".join(fmt(v) for v in d["task_range"])+r"}")
        rows.append(name+" & "+str(data["n_tasks"])+" & "+" & ".join(columns)+r" \\")
    rq2 = "\n".join([
        r"\begin{table}[htbp]\centering\caption{Verdict and diagnosis factorial effects on buggy-state target repair. Each cell gives estimate, 95\% task-cluster bootstrap interval, task IQR, and task range. W0/W1 are frozen wording variants; the raw variant field is 0/1 and rep\_id is 0 throughout G2.}\label{tab:v4rq2}",
        r"\resizebox{\linewidth}{!}{\begin{tabular}{lllllll}\hline",
        r"Phase/actor & Tasks & $\tau_V$ & $\tau_D$ & $\tau_{VD}$ & RSI$_{F3}$ & RSI$_{F4}$\\\hline",
        *rows, r"\hline\end{tabular}}\end{table}", "",
    ])
    (directory/"V4_RQ2.tex").write_text(rq2, encoding="utf-8")
    rq3rows = []
    for phase in ("P4_E2", "P5_G3"):
        for actor in ("A1", "A2"):
            o = original["adoption"][phase][actor]
            a = audited["adoption"][phase][actor]
            p = a["mixed_partition"]
            assert p["completed_invalid"]+p["attempted_executor_rejected"]+p["no_invalid_proposal"] == p["n"]
            rq3rows.append(
                f"{phase.replace('_','-')} {actor} & {p['n']} & {p['completed_invalid']}/{p['attempted_executor_rejected']}/{p['no_invalid_proposal']} & "
                f"{o['mixed']['D_total']}/{a['mixed']['D_total']} & "
                f"{o['mixed']['U']:+.4f}/{a['mixed']['U']:+.4f} & "
                f"{o['mixed_minus_correct']['U']:+.4f}/{a['mixed_minus_correct']['U']:+.4f} & "
                f"{o['mixed_minus_B0']['U']:+.4f}/{a['mixed_minus_B0']['U']:+.4f} "+r"\\")
    rq3 = "\n".join([
        r"\begin{table}[htbp]\centering\caption{Mixed feedback: completed/rejected/no invalid proposal, followed by frozen-original/audited-predicate values. Comparisons use the same evaluator within each track.}\label{tab:v4rq3}",
        r"\resizebox{\linewidth}{!}{\begin{tabular}{lllllll}\hline",
        r"Phase/actor & $n$ & Adoption partition & $D$ total & Mean $U$ & $\Delta U$ vs correct & $\Delta U$ vs $B_0$\\\hline",
        *rq3rows, r"\hline\end{tabular}}\end{table}", "",
    ])
    (directory/"V4_RQ3.tex").write_text(rq3, encoding="utf-8")
    measurement_rows = []
    contrast_rows = []
    for actor in ("A1", "A2"):
        o = original["adoption"]["P5_G3"][actor]
        a = audited["adoption"]["P5_G3"][actor]
        od, ad = o["mixed"]["D_total"], a["mixed"]["D_total"]
        measurement_rows.append(
            f"{actor} F-Mixed & {o['mixed']['G_total']}/{a['mixed']['G_total']} & "
            f"{od}/{ad} & {o['mixed']['U']:+.4f}/{a['mixed']['U']:+.4f} & "
            f"{od-ad:+d} & {od/ad:.2f} "+r"\\")
        for reference, label in (("mixed_minus_correct", "F-Correct"),
                                 ("mixed_minus_B0", "$B_0$")):
            co, ca = o[reference], a[reference]
            contrast_rows.append(
                f"{actor} F-Mixed vs {label} & "
                f"{ca['completed_invalid_adoption']:+.4f} & "
                f"{co['U']:+.4f}/{ca['U']:+.4f} & "
                f"{co['damage_per_group']:+.4f}/{ca['damage_per_group']:+.4f} "+r"\\")
    measurement = "\n".join([
        r"\begin{table}[htbp]\centering\caption{P5-G3 dual-track outcomes and paired contrasts. Each slash gives frozen original/audited predicate evaluation on identical saved states. $B_D=D_{\rm original}-D_{\rm audited}$ and MIF is defined when audited $D>0$. Adoption counts are action-level and identical under both tracks.}\label{tab:v4measurement}",
        r"\small\textit{Panel A: F-Mixed cell outcomes}\par",
        r"\begin{tabular}{llllll}\hline",
        r"Actor/cell & $G$ total & $D$ total & Mean $U$ & $B_D$ & MIF\\\hline",
        *measurement_rows, r"\hline\end{tabular}\par\medskip",
        r"\small\textit{Panel B: paired within-track contrasts}\par",
        r"\begin{tabular}{llll}\hline",
        r"Comparison & $\Delta P_{\rm adoption}$ & $\Delta U$ orig/aud & $\Delta\mathrm{E}[D/m]$ orig/aud\\\hline",
        *contrast_rows, r"\hline\end{tabular}\end{table}", "",
    ])
    (directory/"V4_RQ3_Measurement.tex").write_text(measurement, encoding="utf-8")
    policy_rows = [
        r"S0 & Always $B_0$ & Yes & None & All $B_0$ & N/A & N/A\\",
        r"S1 & Highest verifier static accuracy & No & Global & Same V on all strata & V1 before V2 & Accuracy tie: V1\\",
        r"S2 & Highest pooled calibration $U$ & Yes & Global & Same choice on all strata & $B_0$, V1, V2 & None; balanced data\\",
        r"S3 & Highest actor-pooled calibration $U$ & Yes & Actor & Per actor & $B_0$, V1, V2 & None; balanced data\\",
        r"S3-Matched & Highest matched calibration $U$ & Yes & Actor,kind,level & Per frozen eight strata & $B_0$, V1, V2 & None; balanced data\\",
        r"S4 & Highest plug-in predicted $K$ & Yes & Actor,kind,level & Per frozen eight strata & $B_0$, V1, V2 & Actor-pooled $r_F$; else zero\\",
    ]
    strategy = "\n".join([
        r"\begin{table}[htbp]\centering\caption{Frozen P5 selection strategies. Candidate tie order is $B_0$, V1, V2. S1 excludes $B_0$ by design. S4 uses the pre-frozen empty-false-negative-cell fallback.}\label{tab:v4strategy}",
        r"\resizebox{\linewidth}{!}{\begin{tabular}{lllllll}\hline",
        r"Rule & Selection score & Uses $B_0$ & Strata & Frozen mapping & Tie order & Fallback\\\hline",
        *policy_rows, r"\hline\end{tabular}}\end{table}", "",
    ])
    (directory/"V4_Strategies.tex").write_text(strategy, encoding="utf-8")
    policy = []
    for name in ("S0", "S1", "S2", "S3", "S3-Matched", "S4"):
        a, b = original["policy"][name]["J"], audited["policy"][name]["J"]
        policy.append(f"{name} & {a:.4f} & {b:.4f} & {b-a:+.4f} "+r"\\")
    dual = "\n".join([
        r"\begin{table}[htbp]\centering\caption{Held-out G1 frozen-policy utility under both evaluators. All choices and task branches are identical; G1 has zero whole-task-fallback corrections.}\label{tab:v4policy}",
        r"\begin{tabular}{llll}\hline",
        r"Policy & Original $J$ & Audited $J$ & Difference\\\hline",
        *policy, r"\hline\end{tabular}\end{table}", "",
    ])
    (directory/"V4_Policy.tex").write_text(dual, encoding="utf-8")
    evidence = {}
    for line in provenance_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| protocol/P5_PREDICTION_MODEL.json") or line.startswith("| runs/p5_generalization_01/manifest.json"):
            cells = [cell.strip() for cell in line.split("|")[1:-1]]
            evidence[cells[0]] = {"created": cells[1], "sha256": cells[3]}
    model = evidence["protocol/P5_PREDICTION_MODEL.json"]
    manifest = evidence["runs/p5_generalization_01/manifest.json"]
    def short_time(value):
        return value.split("T")[1][:8]+" UTC"
    provenance = "\n".join([
        r"\begin{table}[htbp]\centering\caption{Policy stratum provenance. SHA-256 prefixes are abbreviated here; full hashes and filesystem chronology are in the protocol provenance report. Timestamps corroborate but do not cryptographically prove historical order.}\label{tab:v4provenance}",
        r"\resizebox{\linewidth}{!}{\begin{tabular}{lllll}\hline",
        r"Design & Features & Evidence & File creation & Held-out $J$\\\hline",
        f"Initial sketch & Actor $\\times$ Level (4) & Anchor 13 design sketch & No policy file & 0.0767 post-hoc "+r"\\",
        f"Frozen implementation & Actor $\\times$ Kind $\\times$ Level (8) & model SHA {model['sha256'][:12]} & {short_time(model['created'])} & 0.0691 "+r"\\",
        f"G1 start marker & Held-out manifest & manifest SHA {manifest['sha256'][:12]} & {short_time(manifest['created'])} & N/A "+r"\\",
        r"\hline\end{tabular}}\end{table}", "",
    ])
    (directory/"V4_Provenance.tex").write_text(provenance, encoding="utf-8")
    return 6


if __name__ == "__main__":
    print(generate(Path("protocol/CANONICAL_METRICS_ORIGINAL.json"),
                   Path("protocol/CANONICAL_METRICS_AUDITED.json"),
                   Path("manuscript/tables_v04")))
