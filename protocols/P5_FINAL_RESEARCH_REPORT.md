# P5 final research report

## Integrity and scope

All 21 pre-registered P5 hashes and 91 pre-P5 archive hashes verified. Scheduled API requests: 2500; durable HTTP attempt reservations: 2511; logged HTTP attempts: 2510; unmatched reservations after interruption: 1; hard ceiling: 5000. Observed records: preflight 4, calibration 768, G1 768, G2 480, G3 288. The third model family was deferred as authorized. Logged token usage: 912017 prompt and 107778 completion; estimated API cost at frozen rates: USD 0.7928.

## Failure accounting

| Stage | Runs | Logged HTTP | Protocol | Transport | Execution | Evaluator | Hard violation |
|---|---|---|---|---|---|---|---|
| calibration | 768 | 865 | 0 | 0 | 7 | 0 | 2 |
| G1 | 768 | 868 | 1 | 0 | 9 | 0 | 10 |
| G2 | 480 | 484 | 0 | 0 | 0 | 0 | 10 |
| G3 | 288 | 289 | 0 | 0 | 5 | 0 | 23 |

## Independent replication

Heldout G1: D1=-0.0243, D2=-0.0170, I12=-0.0073, task-cluster 95% CI [-0.0156, 0.0000]. Detailed K values, level and verifier accuracy appear in G1 analysis.json. B0 ceiling rates by level and kind: L2:code=0.6667, L2:state=0.8333, L3:code=0.6667, L3:state=0.6667.

| Verifier | Heldout accuracy | Sensitivity | Specificity | K with A1 | K with A2 |
|---|---|---|---|---|---|
| V1 | 0.8333 | 0.7500 | 0.9167 | -0.0021 | 0.0017 |
| V2 | 1.0000 | 1.0000 | 1.0000 | 0.0222 | 0.0188 |

## Frozen-policy deployment

| Policy | Utility | Gain vs S0 | 95% CI | Regret | Hard violation | Clean damage |
|---|---|---|---|---|---|---|
| S0 | 0.0667 | 0.0000 | [0.0000, 0.0000] | 0.0231 | 0.0417 | 0.0000 |
| S1 | 0.0872 | 0.0205 | [0.0000, 0.0436] | 0.0026 | 0.0000 | 0.0000 |
| S2 | 0.0872 | 0.0205 | [0.0000, 0.0436] | 0.0026 | 0.0000 | 0.0000 |
| S3 | 0.0872 | 0.0205 | [0.0000, 0.0436] | 0.0026 | 0.0000 | 0.0000 |
| S3-Matched | 0.0691 | 0.0024 | [-0.0052, 0.0125] | 0.0207 | 0.0208 | 0.0000 |
| S4 | 0.0691 | 0.0024 | [-0.0052, 0.0125] | 0.0207 | 0.0208 | 0.0000 |
| Hindsight | 0.0898 | 0.0231 | [0.0052, 0.0453] | 0.0000 | 0.0052 | 0.0000 |

Prediction MAE=0.0171; RMSE=0.0213. S4 minus S3-Matched=0.0000, paired task-bootstrap 95% CI [0.0000, 0.0000]. Verifier-only sensitivity is in P5_POLICY_EVALUATION.json. Verifier plus Actor tokens, latency and USD estimates per 24 independent task/Actor decisions are in P5_COST_AUDIT.json.

## Mechanism and closure gate

G2 A1/A2 RSI_F3: -0.1667/0.0000; RSI_F4: 0.7083/0.0833. G3 attempted/completed/rejected invalid adoption: 0.1458/0.1458/0.0000. G3 mixed-feedback completed invalid adoption: A1=0.2917, A2=0.0000. 

## Section 八 Post-P5 Closure Gate 裁决

S4 相对同分层经验策略 S3-Matched 未证明额外收益；按 Section 八放弃方法优势主张。 留出集交互未达到预设实用阈值；机制结论应以任务和反馈条件的适用边界为核心。 B0 天花板率在四个领域均至少为 2/3，后续任务扩展仅考虑 Section 八允许的有限 L4 补充。 后续以实证论文构建为主，保留条件依赖和负向证据。
