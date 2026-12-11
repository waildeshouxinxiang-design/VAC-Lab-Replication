# Novelty and claim boundary

**Forbidden claim:** “first to show verification can hurt LLMs.” Prior self-correction and APR work already documents harmful correction and overfitting.

- **C1, repair suppression:** Paired B0 and verifier interventions identify lower repair probability under misleading diagnosis. P4-E1 separately manipulates verdict and diagnosis; P5-G2 tests the mechanism on held-out L2/L3 tasks. The A1 effect replicates; A2's P4 interaction magnitude does not.
- **C2, error propagation:** Mixed-validity feedback is tracked at three stages: attempted change, executor rejection, and completed invalid adoption. Check-group-level damage includes coupled constraints and is not interchangeable with branch counts. P5-G3 clarifies metadata and complexity dependence.
- **C3, deployment benefit:** M3 expresses incremental utility as repair gain minus collateral cost, and tests a selection rule out of sample. It is an accounting and prediction framework, not demonstrated superiority to simple baselines.
- **C4, decision equivalence:** With plug-in estimates and identical stratum/candidate sets, maximizing M3's estimated gain is algebraically identical to maximizing matched empirical utility. The proof does not imply out-of-sample optimality; S4 equals S3-Matched and loses to simpler pooled rules in the observed held-out set.

The work establishes effects in frozen VAC-Lab tasks with two commercial API model families, one prompt and decoding configuration per phase, and an atomic executor. It does not establish causal mechanisms in arbitrary deployed agents, human-in-the-loop validation, third-model transport, or benefits of a new policy. The quantitative conclusion rests on task-cluster resampling over twelve base-task clusters per split; clustered uncertainty and fixed-task selection limit population inference.
