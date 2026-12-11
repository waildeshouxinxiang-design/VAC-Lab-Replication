# P4 verifier deployment benefit model

Research line R2.3: verifier-induced intervention failure. The P3 task-balanced prevalence is `p_b=0.5`; each task has `m=3` check groups. All quantities below are empirical branch means with the frozen P3 failure rule.

## M1: Repair suppression

On buggy states, `s=P(V=fail|buggy)`, `r_T=P(target repaired|V=fail,buggy)`, `r_F=P(target repaired|V=pass,buggy)`, and `q_0=P(target repaired|B0,buggy)`. The total repair probability is `q_V=s*r_T+(1-s)*r_F`. The repair suppression index is `RSI=q_0-r_F`; it is undefined where there are no false-negative pass cases. Empirically, V1 has `s=0.791667`, `r_T=1`, `r_F=0`, and RSI `0.916667` with A1 or `1` with A2. V2 has `s=1`, so its `r_F` and RSI are not identified from P3.

## M2: Adoption validity

For each feedback instruction `i`, `v_i=1` means independently valid, and `a_i=1` means the downstream Actor implemented it. `ValidAdoptionRate=P(a_i=1|v_i=1)` and `InvalidAdoptionRate=P(a_i=1|v_i=0)`. The P3 feedback annotations distinguish correct target repair from invalid collateral modification. Free-text diagnosis and recommendation fields without a verified instruction are coded `uncertain`, rather than assumed valid.

## M3: Deployment benefit

Let `L_V` and `L_0` be mean damaged check groups per branch across both clean and buggy states, with `Delta L=L_V-L_0`. Then

`K = [p_b * (s*r_T+(1-s)*r_F-q_0)/m] - [Delta L/m] = Delta U_repair - Delta U_damage`.

The sensitivity break-even threshold, if `r_T-r_F != 0`, is `s*=(q_0-r_F+Delta L/p_b)/(r_T-r_F)`. When `r_F` is unobserved, `s*` is unidentified. The exact identity is checked overall, separately for code/state, and for all 12 tasks in `intervention_decomposition.csv`; maximum numerical residual is below `3e-17`.

| Pair | Repair component | Negative damage component | K |
|---|---:|---:|---:|
| V1:A1 | -0.020833 | -0.010417 | -0.031250 |
| V1:A2 | -0.034722 | 0 | -0.034722 |
| V2:A1 | +0.010417 | +0.003472 | +0.013889 |
| V2:A2 | 0 | 0 | 0 |

These are descriptive decompositions of randomized or crossed conditions in P3. E1 and E2 directly manipulate feedback to probe the proposed mechanisms.
