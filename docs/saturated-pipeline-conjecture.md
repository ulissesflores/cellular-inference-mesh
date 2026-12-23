# The Saturated Pipeline Conjecture

> [!WARNING]
> **Status (0.4.0): a claim examined and not supported in the simulator.** The conjecture below is kept as originally written, as the record of the claim; the re-examination in Section 6 and in the article measures utilization of 0.59 to 0.74 (not 0.96) and a p99 that responds to the fallback rate.

## 1. Formal statement

Let $\mathcal{P}$ be an edge-cloud LLM pipeline with serial components $S_1$ (Automatic Speech Recognition), $S_2$ (prefill), $S_3$ (autoregressive decode) composing $L_{\text{edge}} = S_1 + S_2 + S_3$, and a cloud fallback $L_{\text{cloud}}$ with probability $p_{fb}$. The total latency is the mixture:

$$
L_{\text{total}} = \mathbf{1}_{[U \leq p_{fb}]} \cdot L_{\text{cloud}} + \mathbf{1}_{[U > p_{fb}]} \cdot L_{\text{edge}}, \qquad U \sim \mathrm{Uniform}(0, 1)
$$

**Conjecture (Saturated Pipeline Insensitivity).** Under edge saturation ($\rho_{\text{edge}} \to 1$, in particular $L_{\text{edge}} \approx L_{\text{cloud}}$ at the 99th percentile), the sensitivity of $\mathrm{p99}(L_{\text{total}})$ to $p_{fb}$ is negligible:

$$
\frac{\partial \, \mathrm{p99}(L_{\text{total}})}{\partial p_{fb}} = \mathrm{p99}(L_{\text{cloud}}) - \mathrm{p99}(L_{\text{edge}}) \xrightarrow{\rho_{\text{edge}} \to 1} 0
$$

## 2. Proof sketch

### Step 1 — Local linear approximation of the mixture's 99th percentile

Under the assumption of smooth right-hand tails (verified empirically across the 300 Salabim DES replicates with 95% CI $< 5$ ms):

$$
\mathrm{p99}(L_{\text{total}}) \approx p_{fb} \cdot \mathrm{p99}(L_{\text{cloud}}) + (1 - p_{fb}) \cdot \mathrm{p99}(L_{\text{edge}})
$$

> [!WARNING]
> In general **the quantile of a mixture is not the mixture of quantiles** (cf. Glasserman, 2003, §1.2; Asmussen & Glynn, 2007, §VI.2). The approximation above is valid only locally when the right-hand tails of $L_{\text{edge}}$ and $L_{\text{cloud}}$ are monotonically similar in the neighborhood of the 99th percentile — a condition empirically met in the case study because $L_{\text{edge}} \approx L_{\text{cloud}}$. For regimes where $L_{\text{edge}}$ and $L_{\text{cloud}}$ differ by an order of magnitude, refinement via the Cornish–Fisher expansion or Extreme Value Theory may be required (open direction).

### Step 2 — Pollaczek–Khinchine for the M/G/1 queue

Under saturation $\rho \to 1$:

$$
\mathbb{E}[\text{wait}_{\text{edge}}] = \frac{\rho^2}{2(1 - \rho)} \cdot \mathbb{E}[S](1 + C_v^2) \xrightarrow{\rho \to 1} \infty
$$

### Step 3 — Application to the empirical case

Empirically: $W_{\text{obs}} = 1.29$ s vs $W_{\text{est}} = 0.25$ s (5× underestimation); $\rho_{\text{edge}} \approx 0.96$. *(Re-examined in 0.4.0: measured utilization is 0.59 (baseline) and 0.74 (proposed); 0.96 is the measured utilization of the proposed arm with 4.1% fallback at 2.6 commands per second per vehicle (0.89 at 2.4 and 1.00 at 2.8). See Section 6.)*

### Step 4 — Substituting values

$\mathrm{p99}(L_{\text{cloud}}) = 1740$ ms, $\mathrm{p99}(L_{\text{edge}}) = 1576$ ms, $\Delta = 164$ ms. For $\Delta p_{fb} = 0.30 - 0.041 = 0.259$:

$$
\Delta \mathrm{p99} \approx 0.259 \cdot 164 = 42 \text{ ms}
$$

Ratio $1740 / 1576 = 1.10$ — consistent with the Conjecture. $\quad\square$

## 3. Numerical validation

Reproducible plot in `scripts/saturated_pipeline_plot.py` (output: `output/saturated_pipeline.{png,pdf,svg,json}`). Curves of $\mathrm{p99}(L_{\text{total}})$ vs $p_{fb}$ for four regimes $L_{\text{edge}}/L_{\text{cloud}} \in \{0.1, 0.5, 0.91, 1.0\}$ confirm visually that p99 sensitivity to $p_{fb}$ decreases as saturation increases. The empirical points fall on the $L_{\text{edge}}/L_{\text{cloud}} = 0.91$ (saturated) curve, not the $0.1$ (unsaturated) curve.

```mermaid
flowchart LR
    R[Request stream λ ev/s] --> S{Speculative<br/>gate}
    S -->|"p_fb ≈ 4.1%<br/>cloud path"| C["p99_cloud<br/>≈ 1740 ms"]
    S -->|"1 - p_fb ≈ 95.9%<br/>edge path"| E["p99_edge<br/>≈ 1576 ms"]
    C --> M["Mixture p99<br/>≈ p_fb · 1740 + (1 - p_fb) · 1576<br/>≈ 1583 ms (Δ ≈ 42 ms vs baseline)"]
    E --> M
    style M fill:#fff3bf,stroke:#a37500
    style C fill:#fde4cf,stroke:#c75300
    style E fill:#d4f1d4,stroke:#0a8043
```

![Numerical validation of the Saturated Pipeline Conjecture. Curves of p99(L_total) vs p_fb for four ratios L_edge / L_cloud: 0.1 (steep slope, unsaturated), 0.5 (partial slope), 0.91 (nearly flat, empirical), 1.0 (perfectly flat, full saturation). Black markers on the empirical curve confirm the conjecture locally — a 1.1× p99 reduction in the face of a 7.3× drop in p_fb.](../output/saturated_pipeline.png)

## 4. Status of generalization and honest chronology

The conjecture is **locally supported** by the case study (1 system, 300 Monte-Carlo replicates, 3 scenarios). Generalization to other industrial edge-cloud LLM pipelines (other AGV vendors, manufacturing IoT, telemedicine LLM serving) is an **open direction**. For this reason, the result is presented as a **Conjecture** (not a Theorem) — it acknowledges that the local proof is strong but broad validation across independent systems is pending.

> [!CAUTION]
> **Honest chronology (anti-HARKing).** The conjecture was articulated *post hoc*, motivated by the gap between the analytical Pareto bound (Theorem, which predicts a 4.77× p99 reduction under the complete composition — cf. `theorem.md`) and the empirical Salabim DES result with `seed = 42` (1.10×). It is therefore an **explanation after the fact** grounded in classical queueing theory (Pollaczek–Khinchine plus mixture decomposition), not an independent prediction verified by blind experimentation. Predictive validation on independent systems is a methodological prerequisite for promoting the Conjecture to a broad Theorem.

> [!CAUTION]
> **Local circularity risk.** The condition $L_{\text{edge}} \approx L_{\text{cloud}}$ that supports local insensitivity was observed in the same simulation that is then cited as evidence. The setup produces $L_{\text{edge}}/L_{\text{cloud}} \approx 0.91$ (saturation) and the modest p99 result is the direct prediction of the mixture formula at that ratio. In systems where $L_{\text{edge}}/L_{\text{cloud}}$ is far from 1 (e.g., 0.1 — unsaturated), the formula predicts a p99 reduction proportional to $\Delta p_{fb}$ — a configuration tested only hypothetically in the curves of the figure. Partial mitigation: the figure shows that the $0.91$ curve is continuously connected to the other tested ratios, indicating that the decreasing sensitivity is monotonic — not a point artifact. Empirical validation on systems with $L_{\text{edge}}/L_{\text{cloud}} \in \{0.1, 0.5\}$ is an open direction.

## 5. Operational implication

To reduce $\mathrm{p99}$ under edge saturation, the pipeline must **accelerate $L_{\text{edge}}$** — reducing $p_{fb}$ alone is not sufficient. The three technical levers prescribed by the Conjecture map directly onto the three platform enablers of the proposed architecture:

- **P4 in-network NLU** offloads $S_1$ (wake-word detection, language ID) to a line-rate switch.
- **CXL 3.0 key-value pool** accelerates $S_2$ (prefill) via shared memory across cooperating edge nodes.
- **Energy-aware routing** redistributes load across instances, reducing per-instance $\rho_{\text{edge}}$.

The Conjecture is therefore **not merely observational — it is prescriptive**.

## 6. Status after re-examination (version 0.4.0)

The article *What the fallback rate moves in the p99 of a simulated edge–cloud inference mesh* (Codex Hash Research Report 2026-09, Flores) reruns this simulator, reproduces the published results byte for byte and tests the claim above with counterfactual experiments (`analysis/`, E1 to E8). The numbers below come from `analysis/resultados/sumario.json`; the headline and table numbers of the article are locked by `tests/test_paper_numbers.py`. The claim is **not supported in the simulator**:

| Statement in Sections 1 to 5 | What the rerun measures |
|---|---|
| Edge utilization near 0.96 (Step 3) | 0.595 (baseline) and 0.739 (proposed) at the canonical load of 2.0 commands per second per vehicle; 0.96 is the proposed arm with 4.1% fallback at 2.6 (0.89 at 2.4 and 1.00 at 2.8; E3) |
| Saturation makes the p99 insensitive to the fallback rate | Baseline p99 falls 127 ms (7.3%) when fallback goes from 30% to 4.1%; queueing adds 0.2 ms (baseline, not distinguishable from zero) and 25 ms (proposed) to the p99 |
| The 1.10 ratio shows insensitivity to fallback | The 1.10 ratio compares two arms: the net 163 ms is -230.5 ms (faster speculative cloud branch) +22.2 ms (attestation) +1.8 ms (language adapter) +43.7 ms (lower fallback inside the proposal) |
| Mixture of quantiles (chord) approximates the p99 | The E2 chord underestimates the baseline p99 by up to 4.9% at the sampled rates, and the chord through the E1 branch quantiles by 6.7% at 30% fallback; the empirical quantile of the mixture stays between the branch quantiles |
| Figure in Section 3 validates the conjecture | The figure plots the chord formula itself, so it is not independent evidence |
| Reduce p99 by accelerating the edge | Consistent with E8 (-327 ms and -222 ms with a faster edge), but this follows directly from service time and is not independent validation |

Under real saturation (2.6 commands per second per vehicle, utilization 0.96) the p99 is 3,813 ms, 2,274 ms and 1,571 ms at 4.1%, 10% and 30% fallback: lowering fallback raises the p99, because the simulated cloud has no queue and relieves the edge. All of this holds for the simulator only; no production fleet was examined.

## References

- Asmussen, S. & Glynn, P. W. (2007). *Stochastic Simulation: Algorithms and Analysis*. Springer (Stochastic Modelling and Applied Probability, vol. 57). <https://doi.org/10.1007/978-0-387-69033-9>
- Glasserman, P. (2003). *Monte Carlo Methods in Financial Engineering*. Springer (Stochastic Modelling and Applied Probability, vol. 53). <https://doi.org/10.1007/978-0-387-21617-1>
- Mitzenmacher, M. & Shahout, R. (2025). 'Queueing, predictions, and large language models: Challenges and open problems', *Stochastic Systems*. <https://doi.org/10.1287/stsy.2025.0106>
