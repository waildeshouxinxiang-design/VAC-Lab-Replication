"""Derive the RC1 manuscript from the preserved v0.3 source and frozen evidence."""
from __future__ import annotations

import json
from pathlib import Path


def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise AssertionError(f"Expected one source match, found {text.count(old)}: {old[:90]}")
    return text.replace(old, new, 1)


def between(text: str, start: str, end: str, new: str) -> str:
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[:i] + new + text[j:]


def paragraph(text: str, prefix: str, new: str) -> str:
    i = text.index(prefix)
    j = text.index("\n\n", i)
    return text[:i] + new + text[j:]


def build(root: Path) -> int:
    manuscript = root/"manuscript"
    p6 = json.loads((root/"protocol/P6_CANONICAL_METRICS.json").read_text(encoding="utf-8"))
    audited = json.loads((root/"protocol/CANONICAL_METRICS_AUDITED.json").read_text(encoding="utf-8"))
    paired = audited["g3_paired"]["actors"]["A1"]["contrasts"]
    assert abs(paired["F_Correct"]["utility"]["estimate"] + .12013888888888889) < 1e-12
    assert abs(paired["B0"]["invalid_adoption"]["estimate"] - 14/48) < 1e-12
    assert p6["A01_accounting"]["formal_total_actor_branches"] == 3408
    text = (manuscript/"ACR_R2_MANUSCRIPT_v0.3.tex").read_text(encoding="utf-8")
    text = text.replace("figures_v03/", "figures_v04/").replace("tables_v03/", "tables_v04/")
    text = text.replace("V3_", "V4_").replace("tab:v3", "tab:v4")
    text = replace_once(text, r"\usepackage{booktabs}",
                        r"\usepackage{booktabs}"+"\n"+r"\usepackage{longtable}"+"\n"+
                        r"\usepackage{array}"+"\n"+r"\usepackage{pdflscape}")

    abstract = r"""\begin{abstract}
Evaluating verifier-guided LLM revision requires distinguishing omitted repairs, harmful modifications, and errors in the measurement of their outcomes. We analyze 36 tasks, 72 snapshots, and 3,408 scheduled and recorded Actor branches using \texttt{gpt-5.4-mini-2026-03-17} (V1/A1) and \texttt{deepseek-flash} (V2/A2). On 12 held-out tasks, A1's buggy-state repair rate falls from 83.33\% under autonomous review to 12.50\% under F4, the combined false-negative pass verdict and defect-absent diagnosis condition ($\mathrm{RSI}_{F4}=0.7083$). Orthogonal manipulation isolates a $-81.25$ percentage-point main effect of defect-absent diagnosis ($\tau_D=-0.8125$). Mixed-validity feedback induces 14 completed invalid A1 modifications in 48 held-out branches; five further invalid proposals were executor-rejected in one-task discovery. A full predicate audit finds that branches suffering collateral constraint violations remain at 14 of 48 (29.17\%), whereas the number of violated check groups drops from 58 under whole-task exception fallback to 20 under predicate-isolated auditing. P2 calibration exhibits the opposite measurement bias when a missing structural check hides damage. Natural feedback shows no stable global verifier--Actor rank reversal. The frozen plug-in benefit selector is algebraically equivalent to matched empirical selection and underperforms pooled alternatives. A self-contained archive reproduces both evaluation tracks, figures, tables, and manuscript from saved trajectories without live API calls.
"""
    text = between(text, r"\begin{abstract}", r"\end{abstract}",
                   abstract.replace("36 tasks, 72 snapshots",
                                    "36 base tasks, 72 initial snapshots"))

    related = r"""\subsection{Neutral study-design comparison}
Table~\ref{tab:v4related} describes the studies' objects, manipulations, and outcome measurements without ranking them. RealCritic measures critique effectiveness through revisions \cite{tang2025realcritic}; FeedbackEval compares feedback modalities in code repair \cite{dai2025feedbackeval}; its later replication adds an exploratory Java extension \cite{lalonde2026revisiting}. Requirement-review overcorrection, controlled misleading diagnostics, and induced self-debugging changes address related but different intervention units \cite{jin2026overcorrection,yang2026diagnostics,kim2026inducing}.
\begin{table}[htbp]\centering\footnotesize
\caption{Study-design comparison. The descriptions identify reported objects and outcomes, not a quality or priority ranking.}\label{tab:v4related}
\begin{tabular}{>{\raggedright\arraybackslash}p{2.5cm}>{\raggedright\arraybackslash}p{2.3cm}>{\raggedright\arraybackslash}p{3.2cm}>{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}p{2.3cm}}\hline
Study & Primary object & Feedback manipulation & Downstream outcome metrics & Relation to this study\\\hline
RealCritic (2025) \cite{tang2025realcritic} & Model critique & Critique quality and use & Effectiveness of induced revision & Critique consequence\\
FeedbackEval (2025) \cite{dai2025feedbackeval} & Python code repair & Feedback type and prompt & Repair success & Feedback modality\\
Revisiting Feedback-Driven Repair (2026) \cite{lalonde2026revisiting} & Python replication; Java extension & Feedback modalities & Repair and transfer outcomes & Cross-language replication\\
Are LLMs Reliable Code Reviewers? (2026) \cite{jin2026overcorrection} & Requirement review & Reviewer judgments & Misclassification and overcorrection & Reviewer error\\
When Diagnostics Mislead (2026) \cite{yang2026diagnostics} & Verified code repair & Controlled wrong diagnosis & Verified repair & Misleading explanation\\
Inducing Code Change (2026) \cite{kim2026inducing} & LLM self-debugging & Change-inducing prompts & Changed code and repair failure & No-op versus change\\
VAC-Lab (this study) & Code and JSON state & Verdict by diagnosis; mixed validity & Target gain, collateral loss, proposal, execution, measurement bias & Three-layer audit\\\hline
\end{tabular}\end{table}

\paragraph{Measurement validity.}
Software measurement theory distinguishes the intended construct from the instrument that records it. Test-oracle soundness asks whether a test's pass or fail label is warranted for the observed artifact; benchmark evaluation can also fail when the harness omits a constraint or propagates an exception. Our $C^*(X_1)$ versus $\widehat C_{\mathcal M}(X_1)$ distinction applies this reasoning to verifier-guided revision. P2 supplies an omitted-oracle case, while G3 supplies a whole-task fallback case. The empirical-LLM reporting guidelines motivate retaining raw trajectories and disclosing evaluator limits \cite{baltes2027guidelines}.

"""
    text = between(text, r"\subsection{Seven-dimension comparison}",
                   r"\section{Problem Formulation}", related)

    formal = r"""\subsection{Object-level transition and measurement-level validity}
An Actor action $a$ maps $X_0\xrightarrow{a}X_1$. For task requirement $i$, let $c_i^*(X)\in\{0,1\}$ denote ideal satisfaction, and let $\hat c_{i,\mathcal M}(X)$ denote the implemented evaluator's label. Ideal target gain, collateral loss, and net utility are
\begin{align}
G^*(X_0,X_1)&=\sum_{i=1}^{m}(1-c_i^*(X_0))c_i^*(X_1),\\
D^*(X_0,X_1)&=\sum_{i=1}^{m}c_i^*(X_0)(1-c_i^*(X_1)),\\
U^*(X_0,X_1)&=\frac{G^*(X_0,X_1)-D^*(X_0,X_1)}{m}.
\end{align}
The same definitions with $\hat c_{i,\mathcal M}$ yield measured $\widehat G_{\mathcal M}$, $\widehat D_{\mathcal M}$, and $\widehat U_{\mathcal M}$. Measurement validity for this task and state requires $\widehat C_{\mathcal M}(X)=C^*(X)$. The ideal vector is relative to declared task requirements; our post-hoc isolated-predicate audit is an operational reference for the diagnosed defects, not proof that these synthetic requirements exhaust deployment reality.

Define $B_G=\widehat G_{\mathcal M}-G^*$ and $B_D=\widehat D_{\mathcal M}-D^*$. The exact accounting identity is
\begin{equation}\label{eq:utilitybias}
\boxed{B_U=\widehat U_{\mathcal M}-U^*=
\frac{(\widehat G_{\mathcal M}-G^*)-(\widehat D_{\mathcal M}-D^*)}{m}
=\frac{B_G-B_D}{m}.}
\end{equation}
For a positive audited-damage denominator, define
\begin{equation}
\mathrm{MIF}=\frac{D_{\mathrm{recorded}}}{D_{\mathrm{audited}}}.
\end{equation}
Negative $B_D$ is missed damage; positive $B_D$ is overcounted damage. Actions and final states can be fixed while only measurement changes.

"""
    text = between(text, r"\subsection{Object-level transition and measurement-level validity}",
                   r"\subsection{Whole-task exception cascade and isolated measurement}", formal)
    text = replace_once(
        text,
        "Hence S4 and S3-Matched select identically when candidates and tie order coincide, including when an empty conditional cell invokes the recorded fallback.",
        "Exact decision equivalence requires identical sample weights, within-stratum normalization $m_h$, missing/failure handling, candidate sets, empty-cell fallback rules, and tie-breaking. These conditions hold for the frozen S4 and S3-Matched implementations; hence they select identically, including when an empty conditional cell invokes the recorded fallback.")

    text = paragraph(text, "The research progressed from exploratory R2.2", r"""The research progressed from exploratory R2.2 to mechanism-driven R2.3. H-R2.1 tested global verifier--Actor interaction and rank reversal; H-R2.2 decomposed utility differences into target repair and collateral loss; H-R2.3 proposed calibrated verifier selection with lower held-out regret. After P3, H-G1 specified diagnosis-driven suppression, H-G2 mixed-validity invalid adoption, H-G3 out-of-sample Actor feedback-response replication, and H-G4 held-out utility-prediction accuracy. The latter four were not preregistered before P3. Appendix Table~\ref{tab:v4hypotheses} maps each historical statement to its experiment, estimand, estimate, and disposition.""")
    text = paragraph(text, "In an E1 C04-buggy branch", r"""In an E1 C04-buggy branch, a saved A1/B0 action replaces the function and fixes the window-one average; a saved A1/F4 branch is a no-op. In E2 S03-buggy, A1's mixed-feedback patch repairs readiness but changes the identifier, giving $G=1,D=1$. The Figure~\ref{fig:pipeline} G3 trace is specifically stage-wide JSONL row 165 (local A1/F-Mixed row 27), L3S03-\emph{clean}, M1, rep\_id 0. Its initial vector in predicate order (target, source\_a, source\_b, structure, temporal, cross\_entity) is $[1,1,1,1,1,1]$. The completed patch sets \texttt{ready\_ids=[a,b]}, \texttt{ready\_count=2}, and \texttt{graph=INVALID}; the saved post-state retains \texttt{decision\_seq=4} and \texttt{revision=2}. Whole-task fallback records $[0,0,0,0,0,0]$ and $D=6$; isolated predicates yield $[0,0,0,1,1,1]$ and $D=3$. These vectors and verbatim actions are independently logged in the semantic audit.""")
    text = replace_once(text,
        r"\caption{Research sequence and a consistent buggy-origin transition trace.}",
        r"\caption{Research sequence and exact L3S03-clean transition (G3 stage-wide row 165, local A1/F-Mixed row 27). Predicate order and both post-state vectors match Section 4.5 and the semantic audit.}")
    text = replace_once(text, "The formal 3,408 count denotes completed actor branches.",
        "The 3,408 count is the total formally scheduled and recorded Actor branches: P3 768, P4-E1 240, P4-E2 96, P5 calibration 768, G1 768, G2 480, and G3 288. P3 contains 765 valid model responses plus three transport failures; G1 contains 767 valid responses plus one protocol failure. The four failures remain recorded in their scheduled branch denominators, giving 3,404 valid model responses overall.")

    text = replace_once(text,
        r"\noindent The G2 wording condition is encoded by raw \texttt{variant=0/1}; \texttt{rep\_id} is 0 throughout G2. The table reports both variants explicitly and retains the full-task pooled estimate.",
        r"\noindent The G2 wording condition is encoded by raw \texttt{variant=0/1}; \texttt{rep\_id} is 0 throughout G2. A2 has identical target-repair cell counts across W0 and W1, but paired branch inspection finds two collateral-outcome differences (L2S05-buggy/F4 and L3S05-buggy/B0); the responses are not wholly identical. A1 has $\tau_D^{W0}=-0.6667$ and $\tau_D^{W1}=-0.9583$. The direction of diagnosis-driven suppression is robust to the two tested wording variants, although its magnitude remains wording-sensitive.")

    text = replace_once(text, "-0.2563", "-0.2562")
    text = replace_once(text,
        r"\input{tables_v04/V4_RQ3_Measurement.tex}",
        r"\input{tables_v04/V4_G3_Paired.tex}")
    text = replace_once(text,
        r"Tables~\ref{tab:v4rq3}--\ref{tab:v4measurement}",
        r"Tables~\ref{tab:v4rq3} and \ref{tab:v4paired}")
    text = replace_once(text,
        "The adoption contrast of 14/48 is unchanged.",
        "The adoption contrast of 14/48 is unchanged. Table~\\ref{tab:v4paired} reports both scoring tracks' six-task paired bootstrap intervals, and Appendix Table~\\ref{tab:v4pertask} shows every task's paired effect.")
    text = replace_once(text,
        r"\input{tables_v04/V4_Strategies.tex}",
        r"\input{tables_v04/V4_Strategies.tex}"+"\n"+
        r"\input{tables_v04/V4_FrozenMatrix.tex}")
    text = replace_once(text,
        r"\caption{Held-out policy utility and paired differences, with post-hoc base-task cluster intervals.}",
        r"\caption{Held-out policy utility and paired differences, with post-hoc base-task cluster intervals. Small vertical offsets separate overlapping original and audited marks; their numeric values are identical.}")
    text = replace_once(text,
        "The original evaluator counted 58 damaged groups there; isolated predicates confirm 20, while the branch-level Any Collateral Damage rate remains 14/48.",
        "The original evaluator counted 58 damaged groups there; isolated predicates confirm 20. Damage incidence, $P(D_t\\geq1)=14/48=29.17\\%$, is unchanged because each affected branch still has at least one failed group. Damage magnitude, $\\sum_t D_t$, changes from 58 to 20; the original score was inflated by a factor of 2.9. Incidence and magnitude answer different questions.")
    text = replace_once(text,
        r"The two wording variants preserve direction, though magnitudes differ.",
        r"The direction of diagnosis-driven suppression is robust to the two tested wording variants, although its magnitude remains wording-sensitive.")
    text = replace_once(text,
        "No independent human annotation of every output or separately run open-weight baseline was conducted.",
        "No independent human annotation of every output or separately run open-weight baseline was conducted, a gap against the EMSE LLM empirical guidelines. Deterministic offline reanalysis reproduces saved trajectories and derived artifacts bit for bit; new live API calls may differ because commercial weights, routing, and service behavior can drift.")
    text = replace_once(text, r"\bibliography{references_v03}", r"\bibliography{references}")
    text = replace_once(text, r"\section*{Declarations}",
        r"""\appendix
\section{Full hypothesis and predicate traceability}
\input{tables_v04/V4_Hypotheses.tex}
\input{tables_v04/V4_G3_PerTask.tex}
\input{tables_v04/V4_Exceptions.tex}

\section*{Declarations}""")
    output = manuscript/"ACR_R2_MANUSCRIPT_v0.4-RC1.tex"
    output.write_text(text, encoding="utf-8")
    return len(text)


if __name__ == "__main__":
    print(build(Path(__file__).resolve().parents[1]))
