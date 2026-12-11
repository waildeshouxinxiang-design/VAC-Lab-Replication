"""Derive the versioned v0.3 manuscript from the preserved v0.2 source."""
from __future__ import annotations

import json
from pathlib import Path


def between(text, start, end, replacement):
    i = text.index(start)
    j = text.index(end, i+len(start))
    return text[:i]+replacement+text[j:]


def paragraph(text, beginning, replacement):
    i = text.index(beginning)
    j = text.index("\n\n", i)
    return text[:i]+replacement+text[j:]


def build(root: Path):
    manuscript = root/"manuscript"
    original = json.loads((root/"protocol/CANONICAL_METRICS_ORIGINAL.json").read_text(encoding="utf-8"))
    audited = json.loads((root/"protocol/CANONICAL_METRICS_AUDITED.json").read_text(encoding="utf-8"))
    assert original["branch_count"] == audited["branch_count"] == 3408
    assert original["adoption"]["P5_G3"]["A1"]["mixed"]["D_total"] == 58
    assert audited["adoption"]["P5_G3"]["A1"]["mixed"]["D_total"] == 20
    assert audited["adoption"]["P4_E2"]["A1"]["mixed_partition"]["attempted_executor_rejected"] == 5
    assert abs(audited["factorial"]["P5_G2"]["A1"]["rates"]["B0"]-20/24) < 1e-12
    assert abs(audited["factorial"]["P5_G2"]["A1"]["rates"]["F4"]-3/24) < 1e-12
    assert abs(audited["factorial"]["P5_G2"]["A1"]["effects"]["tau_D"]["estimate"]+0.8125) < 1e-12
    assert abs(original["adoption"]["P5_G3"]["A1"]["mixed"]["U"]+0.17291666666666666) < 1e-12
    assert abs(audited["adoption"]["P5_G3"]["A1"]["mixed"]["U"]+0.04097222222222222) < 1e-12
    assert abs(audited["adoption"]["P5_G3"]["A1"]["mixed_minus_correct"]["U"]+0.12013888888888888) < 1e-12
    assert abs(audited["policy"]["S4"]["J"]-0.06909722222222223) < 1e-12
    assert abs(audited["policy"]["S1"]["J"]-0.08715277777777777) < 1e-12
    assert all(original["policy"][name]["J"] == audited["policy"][name]["J"]
               for name in ("S0", "S1", "S2", "S3", "S3-Matched", "S4"))
    text = (manuscript/"ACR_R2_MANUSCRIPT_v0.2.tex").read_text(encoding="utf-8")
    text = text.replace(
        r"\title{When Verification Makes Agents Worse: Repair Suppression and Collateral Error Propagation in LLM-Based State Revision}",
        r"\title{When Verifier Feedback Harms LLM-Based State Revision: Repair Suppression, Error Propagation, and Measurement Validity}")
    text = text.replace("figures_v02/", "figures_v03/")
    text = between(text, r"\begin{abstract}", r"\end{abstract}", r"""\begin{abstract}
Verifier feedback can fail at three distinct layers: omission and commission in the revised object, and bias in its measurement. Across 36 base tasks, 72 initial snapshots, and 3,408 frozen formal Actor branches, we compare autonomous review, natural verifier feedback, and controlled interventions. First, a misleading diagnosis suppresses repair: A1's buggy-state repair rate on 12 held-out tasks falls from 83.33\% under autonomous review to 12.50\% under the fully discouraging F4 message. Second, mixed-validity feedback induces 14 completed invalid modifications among 48 A1 branches on six held-out tasks; in one-task discovery, five further invalid proposals were executor-rejected. Third, evaluator defects bias measured outcomes in opposite directions even when actions and final states are fixed. In P2 calibration, omitted structural coverage changes B0/A1 utility from an apparent $+0.0833$ to $-0.0833$. A full formal audit finds ten P5-G3 branches with whole-task exception cascades: the focal A1 mixed-feedback cell has 58 damaged groups in frozen original scoring versus 20 in predicate-isolated scoring ($\mathrm{MIF}=2.9$), and mean utility $-0.1729$ versus $-0.0410$. Any Collateral Damage remains 14/48 in both tracks. Natural feedback shows no stable global verifier--actor rank reversal. A repair--damage decomposition gives a conditional deployment threshold, but its frozen plug-in selector is algebraically equivalent to matched empirical-utility selection and underperforms pooled alternatives on held-out tasks. We preserve both measurement tracks and all raw records in an offline reproduction package.
""")
    formal = r"""\subsection{Object-level transition and measurement-level validity}
An Actor action $a$ takes an initial state to a final state, $X_0\xrightarrow{a}X_1$. Relative to the declared task requirements, let the ideal satisfaction vector be $C^*(X_1)=(c_1^*,\ldots,c_m^*)\in\{0,1\}^m$. An implementation $\mathcal M$ produces a measured vector $\widehat C_{\mathcal M}(X_1)=(\hat c_1,\ldots,\hat c_m)$. Measurement validity for this task and state requires $\widehat C_{\mathcal M}(X_1)=C^*(X_1)$. The ideal vector is a task-specification reference, not a claim that our designed checks exhaust every real-world requirement. The independent predicate audit supplies an operational reference for the diagnosed defects.

For an initially passing group, let $D^*$ count actual new violations and $\widehat D_{\mathcal M}$ count recorded failures. Define damage bias and the positive-denominator measurement inflation factor as
\begin{equation}\label{eq:measurementbias}
B_D=\widehat D_{\mathcal M}-D^*,\qquad
\mathrm{MIF}=\frac{D_{\mathrm{recorded}}}{D_{\mathrm{audited}}}\quad(D_{\mathrm{audited}}>0).
\end{equation}
Negative $B_D$ means missed damage; positive $B_D$ means overcounted damage. These equations provide an operational mechanism analysis framework, not new abstract probability theorems. Object-level outcomes still partition into repaired, unresolved, regressed, and preserved states using target gain $G$ and collateral loss $D$. The same $X_1$ can receive different scores when only $\mathcal M$ changes.

\subsection{Whole-task exception cascade and isolated measurement}
Let $E_i(X_1)=1$ if predicate $i$ raises an unhandled exception. The legacy whole-task fallback implements
\begin{equation}\label{eq:cascade}
\widehat C_{\mathrm{old}}(X_1)=
\begin{cases}
(c_1,\ldots,c_m), & \sum_i E_i(X_1)=0,\\
(0,\ldots,0), & \sum_i E_i(X_1)>0 .
\end{cases}
\end{equation}
For a clean initial state with $k\in\{1,\ldots,m\}$ genuinely damaged groups and a triggered exception, the fallback reports $\widehat D_{\mathrm{old}}=m$ instead of audited $D=k$, so $B_D=m-k$ and $\mathrm{MIF}=m/k\leq m$. For a buggy initial state whose target was actually repaired, an exception in a non-target group can simultaneously report $\widehat G_{\mathrm{old}}=0$ instead of $G^*=1$ and $\widehat D_{\mathrm{old}}=m-1$. This latter double distortion is a theoretical possibility; it is not claimed for the ten corrected G3 branches. It motivates auditing every formal phase.

The correction evaluates each predicate in its own exception boundary, assigning $\hat c_g\in\{1,0,\bot\}$. A cleanly evaluated true predicate is confirmed PASS (1); a false result or an exception directly caused by an invalid field governed by that predicate is confirmed FAIL (0); an ambiguous dependency or external evaluator fault is UNKNOWN ($\bot$). Predicate isolation prevents one group's fault from changing another group's score. It is distinct from operating-system sandbox isolation, which restricts privileges of generated code. With known gain $G_k$, known damage $D_k$, and unknown groups that initially passed or failed, $N_{?}^{+}$ and $N_{?}^{-}$, exact branch bounds are
\begin{equation}\label{eq:unknownbounds}
U_{\min}=\frac{G_k-D_k-N_{?}^{+}}{m},\qquad
U_{\max}=\frac{G_k+N_{?}^{-}-D_k}{m}.
\end{equation}
The complete 3,408-branch replay leaves no UNKNOWN. It changes ten G3 branches and no other formal phase.

\subsection{Two empirical directions of measurement bias}
\textit{Case A, P2 underestimation.} Before formal P3, ten calibration S01/A1 rows added an unauthorized top-level \texttt{status=ready}. The v0.2 evaluator omitted a top-level key-set invariant and scored that structural group as passing; v0.2.1 replay detects one additional violation per affected branch ($B_D=-1$). With the same recorded actions and post-states, B0/A1 mean utility changes from $+0.0833$ to $-0.0833$. P2 is a calibration discovery, excluded from the 3,408 formal branches.

\textit{Case B, P5-G3 overestimation.} A malformed structured field triggers Equation~\ref{eq:cascade}. For A1/F-Mixed, the original evaluator records 58 damaged groups and the isolated audit confirms 20 on the identical saved states: $B_D=+38$, $\mathrm{MIF}=58/20=2.9$, and $38/58=65.5\%$ of recorded failures are excess fallback labels. Mean utility changes from $-0.1729$ to $-0.0410$. The two cases point in opposite directions while $a$ and $X_1$ remain fixed.

"""
    text = between(text, r"\subsection{State transition and outcome taxonomy}",
                   r"\subsection{Natural feedback and interaction}", formal)
    text = paragraph(text, "Our primary contribution is empirical evidence", r"""Contribution 01 is an object-level omission failure: a false defect-absent diagnosis suppresses repairs an Actor performs under autonomous review. P4-E1 discovers the pathway, and P5-G2 tests it on 12 disjoint held-out tasks. Contribution 02 is object-level commission: mixed-validity feedback can carry an invalid recommendation through Actor proposal and Executor guards into a damaged final state. P4-E2 reveals completed and rejected proposals; P5-G3 tests completed edits on six held-out state tasks. Both findings are conditional on Actor and task.""")
    text = paragraph(text, "The study also yields a measurement finding.", r"""Contribution 03 is measurement-level failure. P2 calibration exposes damage underestimation when the evaluator omits a structural invariant: the same S01 actions and post-states change B0/A1 mean utility from $+0.0833$ to $-0.0833$ after repair of the check. A global replay of all 3,408 formal branches exposes the opposite bias in P5-G3: whole-task exception fallback changes ten branch vectors, marking 38 independently passing groups as failed. For A1/F-Mixed, the frozen-original $D=58$ becomes audited $D=20$ without changing any action or final state. We report both tracks as a post-hoc measurement correction and withdraw the earlier per-group severity partition.""")
    text = paragraph(text, "The analytical contribution is M3", r"""The analytical framework is M3, a repair--damage deployment decomposition. It states the sensitivity threshold for positive incremental utility while separating initially buggy repair gains from collateral loss. Proposition~1 proves that the frozen plug-in M3 selector is algebraically equivalent to matched empirical-utility selection under the same candidates and tie handling. The eight-stratum frozen selector underperforms pooled alternatives on held-out G1; a four-stratum variant was inspected only after the fact. These are a negative methodological finding and a small-sample stratification limit, not a distinct selection advantage.""")
    related = r"""
\subsection{Seven-dimension comparison}
Table~\ref{tab:v3related} compares explicit design features rather than assigning a general quality ranking. FeedbackEval and its Java extension study feedback types and transfer across languages \cite{dai2025feedbackeval,lalonde2026revisiting}; RealCritic emphasizes downstream critique effectiveness \cite{tang2025realcritic}. Requirement-review overcorrection concerns verifier misjudgment, whereas induced-change self-debugging distinguishes unchanged code from failed repair \cite{jin2026overcorrection,kim2026inducing}. Controlled misleading diagnosis is closest to our omission manipulation \cite{yang2026diagnostics}. A dash means that a dimension is not explicitly reported as a joint feature of the cited design; it does not assert the phenomenon is absent.
\begin{table}[htbp]\centering\caption{Explicitly reported design dimensions in related work. C: controlled feedback correctness; VxD: orthogonal verdict by diagnosis; O: omission; D: collateral damage; E/P: execution versus proposal; H: disjoint held-out task replication; A: evaluator measurement audit. Y=explicit; --=not an explicit joint design feature.}\label{tab:v3related}
\resizebox{\linewidth}{!}{\begin{tabular}{llllllll}\hline
Study & C & VxD & O & D & E/P & H & A\\\hline
RealCritic \cite{tang2025realcritic} & -- & -- & -- & -- & -- & -- & --\\
FeedbackEval \cite{dai2025feedbackeval} & -- & -- & -- & -- & -- & -- & --\\
Revisiting Feedback-Driven Repair \cite{lalonde2026revisiting} & -- & -- & -- & -- & -- & Y & --\\
Are LLMs Reliable Code Reviewers? \cite{jin2026overcorrection} & -- & -- & -- & -- & -- & -- & --\\
When Diagnostics Mislead \cite{yang2026diagnostics} & Y & -- & Y & -- & -- & -- & --\\
Inducing Code Change \cite{kim2026inducing} & -- & -- & Y & -- & -- & -- & --\\
This study & Y & Y & Y & Y & Y & Y & Y\\\hline
\end{tabular}}\end{table}
"""
    text = text.replace(r"\section{Problem Formulation}", related+"\n"+r"\section{Problem Formulation}", 1)
    formulation = r"""\subsection{M3 repair--damage deployment decomposition}
Let $p_b=P(Y_0=0)$ be buggy-state prevalence. On buggy states, $s=P(V=\mathrm{fail}\mid Y_0=0)$, $r_T=P(G=1\mid V=\mathrm{fail},Y_0=0)$, $r_F=P(G=1\mid V=\mathrm{pass},Y_0=0)$, and $q_0=P(G=1\mid B_0,Y_0=0)$. Then
\begin{equation}
q_V=s r_T+(1-s)r_F,\qquad \mathrm{RSI}_{\mathrm{FN}}=q_0-r_F.
\end{equation}
Natural false negatives occur on a selected task subset, so an empirical $\mathrm{RSI}_{\mathrm{FN}}$ must condition both $q_0$ and $r_F$ on that same subset. In the orthogonal controlled interventions, define $\mathrm{RSI}_{F4}=q_0-q_{F4}$ and $\mathrm{RSI}_{F3}=q_0-q_{F3}$ across the same full task set. These are distinct estimands.

If $L$ is expected previously passing groups lost per branch and $\Delta L=L_V-L_{B_0}$, common group count $m$ yields
\begin{equation}\label{eq:m3}
K=\frac{p_b[s r_T+(1-s)r_F-q_0]-\Delta L}{m}
=\Delta U_{\mathrm{repair}}-\Delta U_{\mathrm{damage}}.
\end{equation}
With heterogeneous $m_t$, the actual estimator averages branch-normalized $(G_t-D_t)/m_t$ before forming $K$. For $p_b>0$ and $r_T>r_F$, strict positive benefit requires
\begin{equation}\label{eq:threshold}
s>s^*=\frac{q_0-r_F+\Delta L/p_b}{r_T-r_F}.
\end{equation}
If $s^*\geq1$, including equality, no $s\in[0,1]$ gives strict $K>0$; if $s^*<0$, every admissible $s$ does. At $s^*=0$, strict benefit requires $s>0$. If $r_T=r_F$, sensitivity drops out and $K=[p_b(r_F-q_0)-\Delta L]/m$. If $r_T<r_F$, the inequality reverses to $s<s^*$. The boundary is conditional, not a validated policy.

\begin{center}\includegraphics[width=.86\linewidth]{figures_v03/fig_m3_sensitivity_boundary.pdf}\\
\small\textbf{Theoretical boundary figure.} Illustrative M3 threshold $s^*$ as autonomous buggy-state repair $q_0$ varies, holding all other parameters fixed.
\end{center}

"""
    text = between(text, r"\subsection{M3 repair--damage deployment decomposition}",
                   r"\subsection{Proposition 1: plug-in decision equivalence}", formulation)
    proposition = r"""\subsection{Proposition 1: plug-in decision equivalence}
For each frozen stratum $h$, let $n_T,n_F$ be buggy counts receiving fail and pass, $n_b=n_T+n_F>0$, and $n_{R,T},n_{R,F}$ the repaired counts. When both cells are nonempty, the unregularized plug-in gives
\begin{equation}
\hat s\hat r_T+(1-\hat s)\hat r_F
=\frac{n_T}{n_b}\frac{n_{R,T}}{n_T}+
\frac{n_F}{n_b}\frac{n_{R,F}}{n_F}
=\hat q_V.
\end{equation}
For the empty $n_F=0$ case, $\hat s=1$ and $(1-\hat s)\hat r_F=0$ for any finite fallback $\hat r_F$; the equality still holds exactly. The $n_T=0$ case is symmetric if its fallback is finite. With balanced clean/buggy calibration and damage estimated on the same branch set, $\hat K_h(v)=\hat U_h(v)-\hat U_h(B_0)$. Subtracting the common baseline preserves every strict ordering and tie. Hence S4 and S3-Matched select identically when candidates and tie order coincide, including when an empty conditional cell invokes the recorded fallback. A regularized or independently informed estimator could differ, but none was prospectively tested.

"""
    text = between(text, r"\subsection{Proposition 1: plug-in decision equivalence}",
                   r"\section{Experimental Methodology}", proposition)
    text = text.replace(
        r"M1 is \texttt{gpt-5.4-mini-2026-03-17} (V1/A1) and M2 is \texttt{deepseek-flash} (V2/A2).",
        r"V1/A1 use \texttt{gpt-5.4-mini-2026-03-17}; V2/A2 use \texttt{deepseek-flash}. M0 and M1 refer only to metadata representation conditions, never model families.")
    text = paragraph(text, "Code proposals replace a Python function;", r"""Code proposals replace a Python function; state proposals use JSON patches with supported set, remove, or append operations. The worker applies each branch independently. Windows native AppContainer confinement and a suspended Job process are used for generated code, with API credentials removed from the child environment. The state executor validates operation structure and applies a proposal atomically or rejects it. A hidden evaluator scores the result. The post-hoc global validity audit re-evaluates each saved check-group predicate in its own exception boundary, using confirmed PASS (1), confirmed FAIL (0), or evaluation UNKNOWN ($\bot$). An exception caused by an invalid Actor modification to a field directly governed by the predicate is confirmed FAIL; ambiguous external faults are UNKNOWN and receive exact utility bounds. Across the 3,408 formal branches, only 10 G3 branches change; 38 original false labels become PASS, 22 remain FAIL, and no UNKNOWN occurs. Code candidates showed zero per-case unexpected exceptions causing whole-branch abort. Check groups remain statistically dependent. Any Collateral Damage is $P(D_t\geq1)$.\footnote{The historical raw JSONL field is named \texttt{hard\_violation}; it equals the branch indicator \texttt{damaged > 0} and does not encode per-group severity.}""")
    text = paragraph(text, "P2 exposed four measurement threats:", r"""P2 exposed four measurement threats: CF-01 prompt anchoring, CF-02 semantic inconsistency between requirements and checks, CF-03 payload drift, and CF-04 an evaluator blind spot. Retrospective replay after CF-04 shifted one calibration B0:A1 utility from $+0.0833$ to $-0.0833$. These drove pre-P3 hardening. A distinct post-hoc global audit of all P3--P5 formal branches found the later G3 exception cascade. The frozen original and audited predicate tracks, plus exact per-cell changes, are archived separately.""")
    text = text.replace(
        r"\caption{Research sequence and a representative saved transition. The G3 trace displays recorded and independent-predicate damage scores.}",
        r"\caption{Research sequence and a consistent buggy-origin transition trace.}")
    text = text.replace(
        r"\input{tables_v02/V2T5.tex}",
        r"\input{tables_v02/V2T5.tex}"+"\n"+r"\input{tables_v03/V3_RQ2.tex}"+"\n"+
        r"\noindent The G2 wording condition is encoded by raw \texttt{variant=0/1}; \texttt{rep\_id} is 0 throughout G2. The table reports both variants explicitly and retains the full-task pooled estimate.")
    text = text.replace("giving an RSI of", "giving an $\\mathrm{RSI}_{F4}$ of")
    text = text.replace("yielding RSI ", "yielding $\\mathrm{RSI}_{F4}$ ")
    text = text.replace("Thus RSI under F4 is", "Thus $\\mathrm{RSI}_{F4}$ is")
    rq3 = r"""\section{RQ3: Collateral Error Propagation}\label{sec:rq3}
P4-E2 isolates mixed-validity feedback on one state task. In A1/F-Mixed, all 16 branches attempted the invalid identifier change: 11 completed it, five proposed it using a prefixed \texttt{snapshot/task\_id} path that the executor rejected atomically, and zero made no invalid proposal. A2/F-Mixed has five completed, zero rejected, and 11 without an invalid proposal. These are exact action and execution-flag counts; the one-task discovery setting does not support a task-population interval.

P5-G3 tests six disjoint held-out state tasks. Its A1/F-Mixed cell has 48 branches: 14 completed invalid modifications and 34 without an invalid proposal. A2/F-Mixed has zero completed invalid modifications. Under the frozen original evaluator, the 14 A1 completed edits produce 58 damaged check groups and mean $U=-0.1729$. The audited predicate evaluator confirms 20 damaged groups and mean $U=-0.0410$ on the same post-states; 38 group failures arose solely from whole-task exception fallback. Ten branches and 12 direct-field predicate exceptions account for all global corrections. Both tracks find Any Collateral Damage on 14/48 focal branches. Figure~\ref{fig:adoption} and Tables~\ref{tab:v3rq3}--\ref{tab:v3measurement} show the separate action and measurement stages. Here $B_D=+38$ and $\mathrm{MIF}=2.9$ for the focal cell; the 65.5\% excess-label share is $38/58$, not a fraction of branches.

For A1, the original mixed-minus-correct utility contrast is $-0.2521$; the audited contrast is $-0.1201$. Relative to $B_0$, the corresponding values are $-0.2563$ and $-0.1243$. Original versus audited normalized collateral loss relative to correct feedback is $0.2042$ versus $0.0722$; relative to $B_0$, it is $0.1958$ versus $0.0639$. These comparisons always use one evaluator within a contrast. The adoption contrast of 14/48 is unchanged. The audited result supports a narrower commission magnitude without erasing completed invalid edits. Neither the raw \texttt{hard\_violation} name nor heuristic group labels establish a hard-versus-coupled severity partition.

\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures_v03/fig5_error_adoption.pdf}\caption{Mixed-feedback proposal outcomes and frozen-original versus audited-predicate damage on identical saved states.}\label{fig:adoption}\end{figure}
\input{tables_v03/V3_RQ3.tex}
\input{tables_v03/V3_RQ3_Measurement.tex}
\input{tables_v02/V2T8.tex}

"""
    text = between(text, r"\section{RQ3: Collateral Error Propagation}",
                   r"\section{RQ4: Benefit Prediction and Selection}", rq3)
    text = text.replace("hard-violation rate", "Any Collateral Damage rate")
    text = text.replace("hard violations", "Any Collateral Damage events")
    text = text.replace("Hard Violation", "Any Collateral Damage")
    text = text.replace("hard-violation", "Any Collateral Damage")
    text = text.replace(r"\input{tables_v02/V2T7.tex}",
                        r"\input{tables_v03/V3_Strategies.tex}"+"\n"+
                        r"\input{tables_v03/V3_Policy.tex}"+"\n"+
                        r"\input{tables_v03/V3_Provenance.tex}")
    text = text.replace(
        r"\section{RQ4: Benefit Prediction and Selection}",
        r"\section{RQ4: Benefit Prediction and Selection}"+"\n"+
        r"The frozen eight-stratum S4 policy yields held-out $J=0.0691$, versus $J=0.0872$ for S1; the supplementary task-cluster bootstrap difference S4 minus S1 is $-0.0181$ with 95\% interval $[-0.0394,-0.0009]$. This interval describes sampling variation over the held-out tasks and does not establish transport to new task populations."+"\n",1)
    text = text.replace(
        r"\caption{Verifier feedback changes an actor decision. B0 bypasses the verifier; the executor distinguishes rejected from applied operations; the independent hidden evaluator scores the final state.}",
        r"\caption{Three-layer causal and measurement map: the saved action changes the task object $X_0\to X_1$; ideal task-specification checks $C^*(X_1)$ and implemented checks $\widehat C_{\mathcal M}(X_1)$ may diverge. $B_0$ supplies no external verifier message.}")
    text = paragraph(text, "The frozen P5 evaluator computes", r"""The global evaluator audit identifies the P5-G3 exception cascade as the only formal score correction. It leaves all P3, P4, P5 calibration, G1, and G2 cells unchanged. The original scoring track remains part of the scientific record; the audited track is a post-hoc measurement correction, not a new treatment. Every focal completed invalid edit still causes at least one confirmed group failure.""") if "The frozen P5 evaluator computes" in text else text
    text = paragraph(text, "Commission is visible at action and post-state levels", r"""Commission is visible at action and post-state levels. P4-E2 A1 attempted invalid adoption on all 16 mixed-feedback branches, but five attempts were executor-rejected. G3 A1 completed 14 invalid edits. The original evaluator counted 58 damaged groups there; isolated predicates confirm 20, while the branch-level Any Collateral Damage rate remains 14/48. This result illustrates why proposal, execution, and measurement require separate audit trails.""")
    text = paragraph(text, "Verifier feedback can fail through omission and commission.", r"""Verifier feedback can fail at three layers: object-level omission and commission, and measurement bias in reported scores. A1's diagnosis-driven repair suppression replicated on 12 held-out tasks, while A2's large discovery interaction did not. P4-E2 exposed five executor-rejected invalid proposals in addition to 11 completed edits. G3 yielded 14 completed invalid A1 modifications in 48 mixed-feedback branches; frozen original scoring recorded 58 damaged groups and audited predicate scoring confirmed 20, with 14/48 branches damaged in both tracks. The post-hoc global audit changed 10 of 3,408 branches, all in G3. P2 provides the opposite measurement direction: an omitted structural invariant masked damage. Natural feedback showed no stable global rank reversal. The frozen M3 plug-in selector equals matched empirical selection by algebra and did not beat pooled alternatives on G1; original and audited held-out policy utilities coincide exactly. Preserved traces and a clean-room offline package make these limits inspectable.""")
    text = text.replace(
        r"\textbf{AI usage disclosure.} Language-model tools assisted with implementation, analysis scripts, literature organization, and manuscript drafting. Human authors are responsible for source verification, interpretation, and final submitted text.",
        r"\textbf{AI usage disclosure.} AI systems participated in problem formulation, hypothesis refinement, experimental protocol design, statistical implementation, literature organization, and manuscript drafting. The human research authority directed study decisions and is responsible for source verification, interpretation, authorship, and final submitted text.")
    text = text.replace(
        r"Neither the raw \texttt{hard\_violation} name nor heuristic group labels establish a hard-versus-coupled severity partition.",
        r"Heuristic group labels do not establish a per-group severity partition.")
    text = text.replace(
        r"The \texttt{hard\_violation} field is a branch-level any-damage flag, not per-group metadata.",
        r"Any Collateral Damage is a branch-level event, not per-group severity metadata.")
    text = text.replace("v0.2 supplemental intervals are post-hoc.", "The supplementary cluster intervals are post-hoc.")
    text = text.replace("with a post-hoc RSI interval", r"with a post-hoc $\mathrm{RSI}_{F4}$ interval")
    text = text.replace(
        "The frozen P5 model uses actor, task kind, and difficulty level, giving eight strata.",
        "The frozen P5 model uses actor, task kind, and difficulty level, giving eight strata. This was a pre-unblinding protocol amendment relative to the Design Authority's initial four-stratum actor-by-level sketch; the filesystem chronology and frozen hashes are documented in the policy provenance report.")
    text = text.replace(r"\bibliography{references}", r"\bibliography{references_v03}")
    # Remove residual uses of the obsolete severity phrase in prose.
    assert "hard-violation" not in text.lower()
    (manuscript/"ACR_R2_MANUSCRIPT_v0.3.tex").write_text(text, encoding="utf-8")
    bibliography = (manuscript/"references.bib").read_text(encoding="utf-8")
    bibliography = bibliography.replace(
        "url={https://arxiv.org/abs/2303.17651}",
        "eprint={2303.17651}, archivePrefix={arXiv}, url={https://arxiv.org/abs/2303.17651}")
    bibliography = bibliography.replace(
        "url={https://arxiv.org/abs/2303.11366}",
        "eprint={2303.11366}, archivePrefix={arXiv}, url={https://arxiv.org/abs/2303.11366}")
    bibliography += "\n@misc{lalonde2026revisiting,\n  author={Louis Lalonde and Wassim Keddache and Thomas Perron Touchette and Leuson Da Silva and Foutse Khomh},\n  title={Revisiting Feedback-Driven LLM Code Repair: A Replication and Exploratory Java Extension},\n  year={2026}, eprint={2609.00362}, archivePrefix={arXiv},\n  doi={10.48550/arXiv.2609.00362}, url={https://arxiv.org/abs/2609.00362}\n}\n"
    (manuscript/"references_v03.bib").write_text(bibliography, encoding="utf-8")
    return len(text)


if __name__ == "__main__":
    print(build(Path(__file__).resolve().parents[1]))
