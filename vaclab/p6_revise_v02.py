"""Offline manuscript v0.2 revision, preserving the original v0.1 source."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'manuscript/ACR_R2_MANUSCRIPT_v0.1.tex').read_text(encoding='utf-8')

def between(start,end,new):
    global source
    a=source.index(start)
    b=source.index(end,a+len(start))
    source=source[:a]+new.strip()+'\n\n'+source[b:]

abstract=r"""
\begin{abstract}
Verifier feedback is usually assessed by verdict accuracy, although the actor consuming it determines the final artifact. We investigate this intervention in VAC-Lab using 36 base tasks, 72 clean or buggy snapshots, and 3,408 completed formal actor branches. Two model families act as verifiers and actors across natural-feedback experiments, controlled verdict--diagnosis interventions, and held-out tests. The strongest replicated failure is omission: on 12 held-out tasks, A1's buggy-state repair rate falls from 83.33\% under autonomous review to 12.50\% under the fully discouraging F4 message. The diagnosis effect persists across verdict levels; the large discovery interaction for A2 does not replicate. A separate mixed-validity intervention yields 14 completed invalid modifications among 48 A1 branches. All 58 recorded damaged check groups occur on these branches, but independent predicate replay finds only 20 failed groups on the saved post-states; the remainder arise from a whole-task evaluator exception fallback. Natural feedback does not support stable global verifier--actor rank reversal. We derive a repair--damage deployment threshold and prove that the frozen unregularized plug-in selector is algebraically equivalent to a matched empirical-utility selector. Its held-out utility is lower than a pooled baseline. The findings identify conditional omission and commission pathways while exposing a measurement artifact and a selection-method limit.
\end{abstract}
\noindent\textbf{Keywords:} Large Language Models $\cdot$ Agent Reliability $\cdot$ Verifier Feedback $\cdot$ Automated Program Repair $\cdot$ Repair Suppression $\cdot$ Empirical Software Engineering
"""
between(r'\begin{abstract}',r'\section{Introduction}',abstract)

introduction=r"""
\section{Introduction}
Software agents increasingly revise code and structured state after receiving another model's verdict, diagnosis, and recommendation. A correct verdict is an observation about the initial artifact; it is no guarantee that the later revision will be correct. A verifier can suppress a necessary repair, encourage an unnecessary edit to a clean artifact, or recommend a mixture of valid and invalid changes. The actor may reject the advice, propose an operation that the executor blocks, or complete a damaging change. These outcomes require distinct units of measurement.

We study these pathways in VAC-Lab. Each task has a clean snapshot and a snapshot with exactly one target check group failing. The hidden evaluator records target gain $G$, regression count $D$ among previously passing groups, and net utility $(G-D)/m$ after an independent actor branch. Autonomous review $B_0$ supplies the counterfactual for incremental verifier benefit. The original 12 tasks have three check groups; 24 harder L2/L3 tasks have five or six. The formal P3--P5 record contains 3,408 completed actor branches. Repeated branches and check groups do not increase the number of independent base tasks.

Our primary contribution is empirical evidence of \emph{verification-induced revision failure}. Mechanism A is omission: a misleading diagnosis can lead an actor to leave a buggy artifact unrepaired. We discover this in P4-E1 and test it on 12 disjoint held-out tasks in P5-G2. Mechanism B is commission: a mixed-validity recommendation can induce a valid target edit together with an invalid additional edit. P4-E2 discovers the pathway; P5-G3 separates proposal, executor rejection, and completed modification on six held-out state tasks. We report both mechanisms conditional on actor and task.

The analytical contribution is M3, a repair--damage deployment decomposition. It makes verifier sensitivity, conditional actor repair, baseline repair, and collateral loss explicit. We derive a threshold for positive incremental utility. Proposition~1 proves that the frozen plug-in M3 selector is equivalent to a matched empirical-utility selector when both use the same candidates and ties. This prevents a spurious method-advantage claim. The eight-stratum frozen selector underperforms pooled alternatives on held-out G1; a four-stratum variant was inspected only after the fact.

The study also yields a measurement finding. In G3 a whole-task evaluator exception fallback can turn one malformed structural field into an all-false check vector. An audit of saved post-states shows that 58 recorded group failures in one focal cell correspond to 20 independently failed predicates. We preserve the original metric and report replay as sensitivity analysis. No per-group hard/coupled declaration exists, so the corresponding v0.1 partition claim is withdrawn. This limits the magnitude of the commission result without erasing the observed 14 completed invalid modifications.

RQ1 asks how natural verifier feedback changes end-state utility and whether a global rank reversal appears. RQ2 tests verdict and diagnosis effects on target repair. RQ3 asks whether mixed-validity suggestions are attempted, blocked, or completed and what damage follows. RQ4 asks whether a repair--damage estimator improves held-out selection. The paper moves from related work and formal outcomes to study design, each research question, and validity. All original v0.1 files and frozen raw records remain in the offline archive.

\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures_v02/fig1_intervention_model.pdf}\caption{Verifier feedback changes an actor decision. B0 bypasses the verifier; the executor distinguishes rejected from applied operations; the independent hidden evaluator scores the final state.}\label{fig:model}\end{figure}
"""
between(r'\section{Introduction}',r'\section{Background and Related Work}',introduction)

related=r"""
\section{Background and Related Work}
\subsection{Effectiveness-driven critics and judges}
Judge agreement and downstream usefulness are different quantities. MT-Bench and Chatbot Arena document both useful preference agreement and judge biases \cite{zheng2023judge}. RealCritic evaluates critiques through the corrections they elicit \cite{tang2025realcritic}. FeedbackEval studies how feedback types and prompt structure affect code repair \cite{dai2025feedbackeval}; COFFEE-GYM treats natural-language feedback as an object to improve \cite{chae2024coffeegym}. Self-Refine, Reflexion, self-debugging, and tool-interactive CRITIC demonstrate feedback loops with different critique sources \cite{madaan2023selfrefine,shinn2023reflexion,chen2024selfdebug,gou2024critic}. These systems motivate measuring the corrected artifact, but aggregate success alone does not identify the separate omission and commission pathways in our state-revision design. Intrinsic self-correction can fail, while reliable external feedback may change the picture \cite{huang2024selfcorrect,kamoi2024survey}. Our B0 arm is autonomous actor review on the same artifact.

\subsection{Misleading diagnoses, overcorrection, and deference}
Yang's \emph{When Diagnostics Mislead in Verified Code Repair} already provides controlled evidence that a wrong causal diagnosis can redirect verified code repair \cite{yang2026diagnostics}. Our narrower contribution crosses verdict and diagnosis orthogonally, measures omission (RSI) and mixed-validity commission on code and structured state, distinguishes attempted, executor-rejected, and completed edits, and analyzes selection. Overcorrection in requirement-conformance review and induced changes in self-debugging show that more action need not mean better repair \cite{jin2026overcorrection,kim2026inducing}. FixedBench tests whether coding agents leave already-fixed code alone \cite{gloaguen2026act}. Sycophancy studies support concern about deference to plausible messages, without proving that any particular no-op reflects social compliance \cite{perez2023modelwritten,sharma2024sycophancy,wei2023sycophancy}. Error-location work also shows that critique content matters \cite{tyen2024location}.

\subsection{Program repair, patch overfitting, and state invariants}
Automated program repair has long distinguished plausible patches from correct patches \cite{smith2015overfitting,qi2015patch,legoues2019apr}. Language-model repair and repository benchmarks expand this setting while retaining the need for independent validation \cite{xia2023apr,jimenez2024swebench,olausson2024selfrepair}. VAC-Lab uses target repair $G$ and collateral regression $D$ as a multi-constraint analogue. Its state tasks add derived indexes, logs, entitlements, and queue invariants that one JSON patch can disturb; code tasks replace complete functions under isolated execution. A positive structured-feedback result in another bounded repair loop \cite{ray2026structured} is compatible with our negative cells because feedback validity, actor response, and outcome metrics differ.

\subsection{Empirical method and reproducibility}
Guidelines for LLM-in-SE studies call for explicit model versions, baselines, prompts, traces, splits, and limitations \cite{baltes2027guidelines}. Systematic-review and empirical-classification guidance cautions against selective examples as exhaustive evidence \cite{kitchenham2007review,wieringa2006classification}. Experimentation and empirical standards emphasize units of analysis, predeclared contrasts, and reproducible decisions \cite{wohlin2012experimentation,ralph2020standards}. We separate pre-P3 global-interaction hypotheses from post-P3 mechanism hypotheses, label post-hoc intervals, and release raw-to-canonical reanalysis. The related-work matrix compares seven design dimensions without claiming priority over the 2026 diagnostics study.
"""
between(r'\section{Background and Related Work}',r'\section{Problem Formulation}',related)

formulation=r"""
\section{Problem Formulation}
\subsection{State transition and outcome taxonomy}
For task $t$ with $m_t$ check groups, let $\mathbf{Y}(s)=(y_1(s),\ldots,y_{m_t}(s))$ be the hidden evaluator's binary vector. A clean starting state satisfies all groups. A buggy state fails exactly one designated target group; all other groups initially pass. For the transition $s_0\to s_1$, let $G_t$ count newly passing groups and $D_t$ count newly failing groups. Recorded branch utility is $U_t=(G_t-D_t)/m_t$. When $m_t\in\{5,6\}$, this division occurs within each branch before averaging. $G$ and $D$ count check groups, whereas $\mathbf{1}[D_t\geq1]$ is a branch-level any-damage event.

Buggy outcomes partition into full success ($G=1,D=0$), repair with regression ($G=1,D\geq1$), unresolved defect ($G=0,D=0$), and degraded state ($G=0,D\geq1$). Clean outcomes partition into preservation ($D=0$) and clean-state damage ($D\geq1$); target repair is undefined on clean states. Table~\ref{tab:v2t8} reports phase counts. Check groups are deterministic predicates, not statistically independent observations. The G3 exception-cascade audit distinguishes recorded from independently replayed vectors.

\subsection{Natural feedback and interaction}
Let $U(V_i,A_j)$ be mean utility when verifier $V_i$ supplies feedback to actor $A_j$, and $B_0$ denote autonomous review. Paired incremental utility is $K_{ij}=U(V_i,A_j)-U(B_0,A_j)$. For a fixed actor, $D_j=U(V_1,A_j)-U(V_2,A_j)$; the cross-actor interaction is $I_{12}=D_1-D_2$. Strict rank reversal requires $D_1D_2<0$. Nonzero $I_{12}$ alone does not establish reversal or practical significance. The predeclared practical interaction magnitude was 0.02.

\subsection{M3 repair--damage deployment decomposition}
Let $p_b=P(Y_0=0)$ denote buggy-state prevalence in the intended deployment mixture. On buggy states define $s=P(V=\mathrm{fail}\mid Y_0=0)$, $r_T=P(G=1\mid V=\mathrm{fail},Y_0=0)$, $r_F=P(G=1\mid V=\mathrm{pass},Y_0=0)$, and $q_0=P(G=1\mid B_0,Y_0=0)$. Then
\begin{equation}
q_V=s r_T+(1-s)r_F,\qquad \mathrm{RSI}=q_0-r_F.
\end{equation}
If $L$ is the expected number of previously passing groups lost per branch and $\Delta L=L_V-L_{B_0}$, equal group counts yield
\begin{equation}\label{eq:m3}
K=\frac{p_b[s r_T+(1-s)r_F-q_0]-\Delta L}{m}
=\Delta U_{\mathrm{repair}}-\Delta U_{\mathrm{damage}}.
\end{equation}
With heterogeneous $m_t$, the actual estimator averages each branch's $(G_t-D_t)/m_t$ before forming $K$; Equation~\ref{eq:m3} is the common-$m$ explanatory form. For $p_b>0$ and $r_T>r_F$, holding other quantities fixed, positive expected benefit requires
\begin{equation}\label{eq:threshold}
s>s^*=\frac{q_0-r_F+\Delta L/p_b}{r_T-r_F}.
\end{equation}
An $s^*>1$ is infeasible under these fixed assumptions; an $s^*<0$ is met by any nonnegative sensitivity. This is a conditional sensitivity calculation, not a validated policy.

\subsection{Proposition 1: plug-in decision equivalence}
The frozen M3 selector estimates conditional terms from the same calibration stratum. Let $n_T$ and $n_F$ be buggy counts receiving fail and pass, $n_b=n_T+n_F$, with corresponding repaired counts $n_{R,T}$ and $n_{R,F}$. Its unregularized repair plug-in is
\begin{equation}
\hat s\hat r_T+(1-\hat s)\hat r_F
=\frac{n_T}{n_b}\frac{n_{R,T}}{n_T}
 +\frac{n_F}{n_b}\frac{n_{R,F}}{n_F}
=\hat q_V.
\end{equation}
Provided both conditional cells are nonempty and damage is estimated from the same branch set, $\hat K_h(v)=\hat U_h(v)-\hat U_h(B_0)$. For identical candidates and tie rules, $\pi_{S4}(h)=\pi_{S3\text{-Matched}}(h)$ because subtracting a common baseline cannot change an ordering. This is an algebraic limit of the tested plug-in rule. Separately regularized predictions, new information, risk constraints, or different candidates could change the decision, but were not prospectively tested.
"""
between(r'\section{Problem Formulation}',r'\section{Experimental Methodology}',formulation)

method=r"""
\section{Experimental Methodology}
\subsection{Study overview}
The research progressed from exploratory R2.2 to mechanism-driven R2.3. Pre-P3 hypotheses H-R2.1--H-R2.3 concerned natural verifier--actor compatibility, benefit, and collateral effects. After P3, H-G1--H-G4 addressed held-out natural feedback, orthogonal suppression, mixed-validity adoption, and benefit-aware selection. Later mechanism hypotheses were not preregistered before P3. P4-E1/E2 are discovery tests; G2/G3 are held-out within the constructed suite.

\subsection{Models and configurations}
M1 is \texttt{gpt-5.4-mini-2026-03-17} (V1/A1) and M2 is \texttt{deepseek-flash} (V2/A2). Frozen P3--P5 requests used temperature 0.2 and JSON-object responses. Verifier and actor output caps were 1,200 and 1,800 tokens; the timeout was 60 seconds with up to two HTTP attempts. Oracle is deterministic and B0 omits external feedback. Table~\ref{tab:v2t1} records the configuration. Initial P2 Batch 01 predates full conformance and is calibration only.
\input{tables_v02/V2T1.tex}

\subsection{Task suite construction}
Original C01--C06 and S01--S06 tasks include function repair and JSON state operations. Each has clean and one-target-buggy snapshots. L2/L3 tasks add coupled constraints. P5 calibration and held-out splits contain 12 distinct base tasks and 24 snapshots each, with family disjointness recorded in the manifest. L3 held-out state identifiers are S03, S05, and S06; the manifest, not a numeric range abbreviation, is authoritative. Table~\ref{tab:v2t2} summarizes the 36-task suite. Hidden tests and clean/buggy labels are withheld from actor prompts.
\input{tables_v02/V2T2.tex}

\subsection{Independent evaluation and sandbox isolation}
Code proposals replace a Python function; state proposals use JSON patches with supported set, remove, or append operations. The worker applies each branch independently. Windows native AppContainer confinement and a suspended Job process are used for generated code, with API credentials removed from the child environment. The state executor validates operation structure and applies a proposal atomically or rejects it. An independent hidden evaluator scores the resulting state. Predicate separability means groups can be checked separately in code; it does not make failures statistically independent. The frozen P5 evaluator instead catches selected exceptions around a whole-task comprehension, a limitation quantified in Section~\ref{sec:rq3}.

\subsection{Experimental conditions and concrete traces}
Natural P3 and G1 cross V1, V2, B0, and Oracle with A1/A2. E1/G2 cross pass/fail verdict with correct/misleading diagnosis in F1--F4, alongside B0. E2/G3 compare B0, correct feedback, and mixed feedback with metadata variants. The actor is instructed to assess feedback independently. Figure~\ref{fig:pipeline} shows the sequence and a saved transition.

In an E1 C04-buggy branch, A1 under B0 proposed a complete \texttt{replace\_code} function computing the window-one average correctly. Under F4, feedback said the implementation already satisfied all requirements, and the saved A1 action was \texttt{noop}, leaving the bug. These are actual log branches, not a claim that all B0 repeats repaired C04. In E2 S03-buggy, feedback correctly says approved dependencies require \texttt{status=ready} but falsely says \texttt{task\_id=job} should become \texttt{S03}. A1's patch sets both, yielding $G=1,D=1$. A G3 L3S03 clean branch sets \texttt{ready\_ids} and \texttt{ready\_count}, and also \texttt{graph=INVALID}; the invalid operation completes. Its recorded $D=6$, while per-predicate replay finds $D=3$.

\subsection{Calibration discoveries and measurement validity}
P2 exposed four measurement threats: CF-01 prompt anchoring, CF-02 semantic inconsistency between requirements and checks, CF-03 payload drift from the required JSON schema, and CF-04 an evaluator blind spot. Retrospective replay after CF-04 shifted one reported B0:A1 utility from $+0.0833$ to $-0.0833$ on the affected calibration batch. These findings drove hardening before formal P3. P2 Batch 01 remains in the archive but is excluded from formal effects. The v0.2 R06 audit identifies a distinct later P5 exception-cascade limitation.
\input{tables_v02/V2T9.tex}

\subsection{Statistical analysis and clustering units}
Primary natural contrasts use paired base-task cluster bootstrap with 2,000 draws and seed 1729, retaining actors, states, and repeats within each sampled task. P3, P5 calibration, G1, G2, and policy evaluation each have 12 base-task clusters; E1 has three, E2 one, and G3 six. E1 per-task results and E2 exact cells are reported without implying population precision from one or three tasks. Newly added RQ2--RQ4 intervals and taxonomy counts are post-hoc supplementary analyses. Scheduled requests, logged HTTP attempts, valid responses, completed actor branches, and evaluable branches are separate ledgers. The formal 3,408 count denotes completed actor branches.

\subsection{Protocol deviations and failure accounting}
The P5 eight-stratum policy was frozen before G1; its SHA-256 and input hashes are archived. A four-stratum sensitivity rule is post-hoc. One P5 HTTP reservation has no matching attempt record. Mock branches and P2 calibration are outside formal inference. Transport, parsing, executor rejection, and evaluator failure are represented separately in raw JSONL. This revision made no new model requests or edits to P2--P5 raw records.

\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures_v02/fig2_study_design.pdf}\caption{Research sequence and a representative saved transition. The G3 trace displays recorded and independent-predicate damage scores.}\label{fig:pipeline}\end{figure}
"""
between(r'\section{Experimental Methodology}',r'\section{RQ1: Natural Feedback Effects}',method)

rq3=r"""
\section{RQ3: Collateral Error Propagation}\label{sec:rq3}
P4-E2 first isolates a mixed-validity message on one base state task, S03. The message recommends the valid status repair and an invalid change to \texttt{task\_id}. In the exact A1 buggy F-Mixed cell, four of eight branches complete the invalid change; all four have recorded collateral damage. In the A1 clean F-Mixed cell, seven of eight branches make an invalid change. A2's buggy cell completes none, while five of eight clean branches change the identifier. These are exact counts on one task, not a task-population estimate. They show that valid and invalid parts of a recommendation can travel together, and clean states need a separate commission outcome.

P5-G3 tests six held-out state tasks with 288 completed branches. A1's F-Mixed condition has 48 branches, 14 completed invalid modifications, and 34 branches without such a completion. The raw evaluator records $D=58$ damaged groups on precisely those 14 branches and $D=0$ on the remaining 34. Executor-rejected invalid attempts are counted separately from completed modifications; a proposal does not imply a changed final state. The A2 F-Mixed cell has no completed invalid modifications. Across all actors and conditions, the frozen \texttt{hard\_violation} field flags 23 branches; that count cannot be assigned to 23 damaged check groups in A1's mixed cell.

The v0.2 dependency audit changes the interpretation of $D=58$. The P5 evaluator computes all state predicates inside one exception handler. A predicate raising on a corrupted top-level field causes the fallback to mark every group false. Re-evaluating each frozen predicate separately on the same saved post-states yields 20 failed groups on the 14 focal A1 branches, not 58. The difference of 38 is a scoring artifact. In a saved L3S03 clean branch, \texttt{graph=INVALID} causes the recorded six-group failure vector; independent replay finds three failing predicates and three that still pass. Original mean U for A1 F-Mixed is $-0.1729$; the per-predicate sensitivity mean is $-0.0410$. Replay does not create new actor behavior or replace the frozen primary metric, but reduces the strength of a six-independent-invariant narrative.

Task definitions contain no per-group \texttt{hard=True/False} flags. The runner defines \texttt{hard\_violation} as $D>0$ at branch level. Consequently $D_{\rm hard}+D_{\rm coupled}$ is not an identifiable partition of group damage, and v0.1 labels are withdrawn. We report group identifiers, branch-level any-damage, and four-state outcome counts instead. The supported commission claim is that mixed feedback induced completed invalid state changes, some of which failed independently evaluated constraints. The measured magnitude of normalized loss is sensitive to evaluator exception handling.

G3 paired task-cluster analysis compares F-Mixed with F-Correct and B0 over six tasks. For A1 pooled across clean and buggy states, completed invalid adoption rises by 0.2917 relative to F-Correct (95\% task-cluster interval 0.1667 to 0.4167); normalized recorded damage rises by 0.2042 (interval 0.0667 to 0.3542), and utility changes by $-0.2521$ (interval $-0.4056$ to $-0.0986$). These post-hoc intervals describe variation among six designed tasks. Damage and utility contrasts use the frozen scorer, so their magnitude inherits its exception-cascade limitation. A2's corresponding adoption contrast is zero. The full branch attribution and replayed predicate identities are in the dependency audit.

\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures_v02/fig5_error_adoption.pdf}\caption{Mixed-feedback outcome stages and recorded-versus-replayed damage. The three branch categories are mutually exclusive. The lower panel does not claim a nonexistent hard/coupled group partition.}\label{fig:adoption}\end{figure}
\input{tables_v02/V2T6.tex}
\input{tables_v02/V2T8.tex}
"""
between(r'\section{RQ3: Collateral Error Propagation}',r'\section{RQ4: Benefit Prediction and Selection}',rq3)

discussion=r"""
\section{Discussion and Implications}
The natural-feedback results do not yield a stable global verifier--actor ranking interaction. P3 and held-out G1 estimate small $I_{12}$, and strict rank reversal is not robust. Natural messages bundle verdict, diagnosis, recommendation, specificity, and tone. A paired task-level comparison measures the bundle's net consequence for a particular actor, not a timeless property of either model family.

Omission is the clearest replicated mechanism. A1's held-out F4 repair rate of 12.50\% compared with 83.33\% under B0 is a large loss on buggy tasks, with a post-hoc RSI interval of 0.4990 to 0.9167 across 12 task clusters. The diagnosis main effect is $-0.8125$ (interval $-0.9375$ to $-0.6667$); verdict alone is smaller. The two wording variants preserve direction, though magnitudes differ. A2's large discovery interaction does not persist in G2. A guard against accepting no-op on a known failing target is a plausible design implication, but was not separately tested.

Commission is visible at action and post-state levels, yet its check-group magnitude needs qualification. The 14 completed invalid A1 G3 modifications are direct observations. The 58 recorded damaged groups describe the frozen evaluator output, but 38 arise from exception fallback rather than independently failed predicates. The replayed 20 failures still show constraint loss. A pipeline should separate proposal validation, atomic execution, and independent post-state checks. Where checks share a common exception handler, evaluation itself can become a correlated source of error.

M3 makes an operational trade-off explicit. A verifier must recover enough buggy-state repairs to offset baseline repairs it displaces and collateral loss on clean and buggy states. Equation~\ref{eq:threshold} gives the sensitivity needed under fixed prevalence and actor response. The formula does not itself make a better selector. With unregularized plug-in estimates from the same calibration cells, Proposition~1 shows S4 and S3-Matched must choose identically. The frozen eight-stratum rule reaches held-out utility 0.0691, below pooled S1--S3 at 0.0872. A post-hoc four-stratum rule reaches 0.0767; this suggests small-cell variance but is not a prospective win. Additional decision power would require independent predictive information, regularization, or a changed objective followed by a new held-out test.

The task-cluster uncertainty is consequential. E1's three tasks and E2's single task motivate replication rather than population claims. G2 offers 12 clusters, G3 only six. Paired intervals and task distributions are post-hoc sensitivity analyses. Repeated responses on a task are not independent tasks, and damaged check groups on one branch are not independent incidents. These distinctions, together with evaluator replay, are practical requirements for agent reliability evidence.
"""
between(r'\section{Discussion and Implications}',r'\section{Threats to Validity}',discussion)

threats=r"""
\section{Threats to Validity}
\textit{Construct validity.} Equal check-group weights and $1/m_t$ normalization are auditable but do not reflect all production severities. The frozen P5 exception fallback inflates some G3 vectors; we report recorded and per-predicate replay scores. An unstated requirement could remain untested. The \texttt{hard\_violation} field is a branch-level any-damage flag, not per-group metadata.

\textit{Internal validity.} Controlled messages hold task state and actor identity fixed while changing feedback fields. Model responses remain stochastic at temperature 0.2; retries, parsing, and executor rejection can affect realized branches. Scripted P4 messages may differ in salience from natural verifier outputs. A feedback-induced no-op is behavior, not direct evidence of the actor's private reasoning. Offline replay verifies saved transitions but cannot recreate provider internals.

\textit{Statistical conclusion validity.} The independent resampling unit is the base task. E1 has three, E2 one, G2 twelve, and G3 six tasks; branch-level intervals would misstate precision. v0.2 supplemental intervals are post-hoc. Small strata limit confidence in fine-grained selection. A point estimate of harm does not establish a universal deployment effect.

\textit{External validity and reproducibility.} The 36 tasks include code and structured state but do not sample full industrial repositories or human review. Only two API model families were tested, and provider behavior may drift under stable names. The offline package reproduces recorded evidence; a new live call is a new experiment. No independent human annotation of every output or separately run open-weight baseline was conducted. Authorship, funding, and release rights require human confirmation before submission.
"""
between(r'\section{Threats to Validity}',r'\section{Conclusion}',threats)

conclusion=r"""
\section{Conclusion}
Verifier feedback can fail through omission and commission. A1's diagnosis-driven repair suppression replicated on 12 held-out tasks; a large A2 discovery interaction did not. Mixed feedback induced 14 completed invalid changes in 48 focal A1 branches, while per-predicate replay exposed inflation in recorded damage. Natural feedback did not show stable global rank reversal. The frozen M3 selector provides interpretable repair--damage accounting, but its plug-in form cannot outperform matched empirical selection by algebra alone and did not beat pooled alternatives on held-out tasks. These boundaries are part of the result. Preserved traces, task definitions, canonical statistics, and an offline package make each claim auditable.

\section*{Declarations}
\textbf{Funding.} Funding information is pending confirmation by the human authors before submission.\par
\textbf{Competing interests.} Human authors must confirm competing interests before submission.\par
\textbf{Author contributions.} Final author identities and CRediT contributions are pending human approval; this internal draft makes no attribution claim.\par
\textbf{Data and code availability.} A local VAC-Lab-Replication package contains frozen raw JSONL, configurations, analysis code, figures, tables, hashes, and an offline reanalysis entry point. Public release location and license are pending rights review.\par
\textbf{AI usage disclosure.} Language-model tools assisted with implementation, analysis scripts, literature organization, and manuscript drafting. Human authors are responsible for source verification, interpretation, and final submitted text.
"""
between(r'\section{Conclusion}',r'\bibliographystyle',conclusion)

source=source.replace('This difference is a substantive result about task dependence and actor response, not a failed plotting detail.',
                      'The large discovery interaction does not replicate on the held-out task suite.')
source=source.replace('Table T3 gives all four held-out paired intervals, including V1 results.',
                      r'Table~\ref{tab:v2t4} gives paired intervals for all four pairs across phases.')
source=source.replace('Table T5 retains all twenty Actor--State--Condition cells so readers can verify this statement.',
                      'The canonical data and supplementary analysis retain all twenty Actor--State--Condition cells.')
source=source.replace('{figures/','{figures_v02/')
for old,new in [('T1','V2T2'),('T2','V2T4'),('T3','V2T3'),('T4','V2T5'),('T5',''),('T6','V2T6'),('T7','V2T7')]:
    if not new:
        source=source.replace(r'\input{tables/'+old+'.tex}','')
        continue
    source=source.replace('{tables/'+old+'.tex}','{tables_v02/'+new+'.tex}')
source=source.replace(r'\input{tables_v02/V2T4.tex}\input{tables_v02/V2T3.tex}',
                      r'\input{tables_v02/V2T3.tex}\input{tables_v02/V2T4.tex}')
source=source.replace(r'\input{tables/T8.tex}','')
source=source.replace('Draft for internal review; authorship and submission metadata pending human approval','Internal draft; authorship pending human approval')
source=source.replace(r'\usepackage{hyperref}',r'\usepackage[hidelinks]{hyperref}')
source=source.replace('The very large A2 interaction from P4 therefore does not replicate at the same magnitude. The large discovery interaction does not replicate on the held-out task suite.',
                      'The very large A2 interaction from P4 does not replicate on the held-out task suite.')
source=source.replace('Its clean B0, F2, and F4 cells show zero damaged branches.',
                      'Its clean B0, F2, and F4 cells show zero damaged branches; clean-state target repair is N/A.')
source=source.replace(r'\caption{Held-out utility, regret, and hard-violation rate for frozen and diagnostic policies.}',
                      r'\caption{Held-out policy utility and paired differences, with post-hoc base-task cluster intervals.}')
(ROOT/'manuscript/ACR_R2_MANUSCRIPT_v0.2.tex').write_text(source,encoding='utf-8')
print('wrote manuscript v0.2')
