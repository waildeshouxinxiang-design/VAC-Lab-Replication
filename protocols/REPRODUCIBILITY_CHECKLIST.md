# Reproducibility checklist against Baltes et al. EMSE LLM guidelines

Source: [Baltes et al., published online 3 November 2026](https://link.springer.com/article/10.1007/s10664-026-10922-3). This is a project self-check, not a claim of editorial endorsement.

| Guideline | Evidence in archive | Status / gap |
|---|---|---|
| Declare LLM use and role | `AI_RESEARCH_CONTRIBUTION.md`; manuscript Methods and Threats | Disclosed; human authorship requires final confirmation |
| Report versions and configurations | `environment/config_*.json`, raw manifests, manuscript Methods | Model IDs, temperature and response format recorded; provider drift remains possible |
| Document system and prompt design | `models/prompts.py`, `models/models.py`, `evaluators/`, protocols | Supplied; hidden checks excluded from actor prompts |
| Report session traces | `raw_data/runs/*`, telemetry and feedback JSONL, SHA inventory | Supplied; confidential fields scanned before packaging |
| Suitable baselines, benchmarks, metrics | B0, Oracle diagnostic arm, multi-group G/D/U, P5 calibration/held-out split | Supplied; task suite is synthetic and designed |
| Include an open LLM baseline | Two API-served model families only | **Not met**; no separately hosted open-weight baseline |
| Validate outputs against human judgment | Deterministic checks and spot audits, no independent human label set | **Not met fully**; independent human evaluation is future work |
| Articulate limitations and mitigations | Manuscript Threats; reconciliation and protocol deviation log | Supplied; further external validation needed |

Offline reproduction uses saved model trajectories, immutable task definitions, both evaluator tracks, and deterministic analysis code. The RC1 archive checks hashes before replay and regenerates the derived JSON, figures, tables, and manuscript without API keys. This is an exact reanalysis of recorded evidence, not a guarantee that new model calls will return identical text. Live API replication remains a new experiment: commercial weights, routing, and service behavior can change under a stable model name. It requires separate credentials, spending authorization, and fresh reporting.

The EMSE guideline to include an open-weight model baseline is not met. Both evaluated families were API-served. The artifact package does not compensate for that external-validity gap, and no open-weight results are inferred.
