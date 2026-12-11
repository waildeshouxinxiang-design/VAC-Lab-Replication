# Related-work evidence matrix (verified 11 December 2026)

The seven design dimensions below are: (1) downstream revision outcome, (2) orthogonal verdict × diagnosis manipulation, (3) omission/repair suppression, (4) commission/invalid adoption, (5) code and structured state, (6) executor rejection separated from completed modification, and (7) deployment selector analysis. A dash means the cited work does not report that element as a central design feature. Entries were checked against the cited preprints or publisher records. See `references.bib` for identifiers.

| Study | Downstream outcome | Orthogonal V×D | Omission | Commission | Code + state | Rejected vs completed | Selector |
|---|---|---|---|---|---|---|---|
| [RealCritic (2025)](https://arxiv.org/abs/2501.14492) | Closed-loop corrected reasoning | — | — | — | — | — | — |
| [FeedbackEval (2025)](https://arxiv.org/abs/2504.06939) | Feedback-driven code repair | — | Feedback type and effectiveness | — | Code | — | — |
| [Overcorrection (ASE 2026)](https://doi.org/10.1007/s10515-026-00638-5) | Requirement-conformance review judgments | — | — | Overcorrection judgment | Code review | — | — |
| [When Diagnostics Mislead (2026)](https://arxiv.org/abs/2612.02545) | Controlled verified code repair | Holds log/verifier fixed; varies diagnosis, not full 2×2 | Wrong-cause redirection | Symptom-only repair preference | Code | — | Diagnostic-screen analysis, not M3 selection |
| [Inducing Code Change (2026)](https://doi.org/10.3390/ai7100392) | Code change and repair success | — | Change inducement | Unproductive changes | Code | — | — |
| **This study** | Target gain, collateral loss, net utility | **Verdict × diagnosis, P4-E1/G2** | **RSI on buggy states** | **Mixed-validity adoption, P4-E2/G3** | **Both** | **Attempted / rejected / completed** | **M3 threshold and plug-in equivalence** |

The 2026 diagnostics preprint already supplies controlled evidence that misleading diagnoses can impair code repair. Our priority claim is therefore narrower: the joint measurement design and held-out two-model boundary, including explicit non-replication of the strong A2 interaction. Our G3 group-damage count is further limited by the evaluator exception cascade documented in `CHECK_GROUP_DEPENDENCY_AUDIT.md`.

Additional grounding: [Zheng et al.](https://papers.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html) studies judge agreement and biases; [Huang et al.](https://openreview.net/forum?id=IkmD3fKBPQ) and [Kamoi et al.](https://aclanthology.org/2024.tacl-1.78/) frame self-correction limits; [Smith et al.](https://doi.org/10.1145/2786805.2786825) and [Qi et al.](https://doi.org/10.1145/2771783.2771791) establish patch-overfitting risks; [Baltes et al.](https://doi.org/10.1007/s10664-026-10922-3) supplies empirical reporting guidance.
