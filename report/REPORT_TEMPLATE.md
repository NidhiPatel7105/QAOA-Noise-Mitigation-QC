# Noise-Aware QAOA with Error Mitigation
### [Team member names]

---

## Abstract
*(Write this LAST, 150–250 words.)* One sentence on why QAOA + noise matters,
one sentence on your method (ablation across ideal / noisy / ZNE / readout
mitigation), one sentence on your headline result (which mitigation
recovered more approximation ratio, and by how much).

---

## 1. Introduction

- Why QAOA matters: leading candidate NISQ-era algorithm for combinatorial
  optimization (Max-Cut, portfolio optimization, scheduling).
- Why noise is the central open problem for near-term quantum hardware.
- **Your contribution**: a controlled ablation study comparing two error
  mitigation techniques (ZNE, readout mitigation) against an unmitigated
  noisy baseline and an ideal upper bound, on Max-Cut.
- One-paragraph roadmap of the rest of the paper.

## 2. Literature Review

Cite and briefly summarize (2–3 sentences each, in your own words):

- **Farhi, Goldstone, Gutmann (2014)** — the original QAOA paper.
- **Preskill (2018), "Quantum Computing in the NISQ era and beyond"** — why
  noise resilience matters before fault tolerance arrives.
- **A recent error mitigation survey** (e.g. Cai et al., "Quantum Error
  Mitigation," Rev. Mod. Phys. 2023) — overview of the mitigation technique
  landscape (ZNE, probabilistic error cancellation, readout mitigation,
  symmetry verification).
- **1–2 papers specifically combining QAOA with mitigation techniques** —
  search for these to establish your novelty gap (what specific comparison
  hasn't been done, or hasn't been done at your problem scale).

*(Search Google Scholar / arXiv for "QAOA error mitigation" and "QAOA NISQ
noise" — cite 5–8 sources total for a solid lit review section.)*

## 3. Methodology

### 3.1 Problem formulation
Max-Cut on a random 3-regular graph, N=6 nodes/qubits. Cost Hamiltonian
derivation: H_C = Σ (1 − Z_i Z_j)/2 over edges (i,j).

### 3.2 QAOA circuit
p=1 layer: H^⊗n initialization, CX-RZ-CX cost unitary per edge, RX mixer per
qubit. [Insert circuit diagram from `qc.draw("mpl")` output.]

### 3.3 Noise model
Depolarizing single/two-qubit gate errors (~0.1% / ~1%) + readout error
(~2%), applied via Qiskit Aer `NoiseModel`. State explicitly that this is a
parametrized model, not a live hardware calibration pull, and why (offline
reproducibility, time budget).

### 3.4 Error mitigation techniques
- **Zero-Noise Extrapolation**: run at noise scale factors [1, 2, 3] (via
  scaled gate error rates), Richardson-extrapolate (linear fit) back to
  scale=0. Note the simplification vs. hardware unitary folding.
- **Readout Error Mitigation**: build a 2^n × 2^n calibration matrix from
  basis-state preparation circuits, invert (pseudo-inverse) to correct
  measured count distributions.

### 3.5 Experimental setup
- Classical optimizer: COBYLA, max 60 iterations.
- Shots per circuit evaluation: 2048.
- Metric: approximation ratio = expected cut / optimal cut (optimal found
  via brute force).
- Problem sizes tested: 4, 6, 8 qubits (fixed graph structure per size).
- **5 independent random seeds per configuration**, controlling both the
  QAOA initial-parameter guess and the simulator's shot sampling —
  results reported as mean ± std rather than a single run, since a single
  run can't distinguish a genuinely better configuration from a lucky seed.

## 4. Results

**[Insert `results/comparison_by_size.png` grouped bar chart, and/or
`results/scaling_trend.png` line chart, here.]**

| Configuration | 4 qubits | 6 qubits | 8 qubits |
|---|---|---|---|
| A: Ideal | *[mean ± std]* | *[mean ± std]* | *[mean ± std]* |
| B: Noisy (no mitigation) | | | |
| C: Noisy + ZNE | | | |
| D: Noisy + Readout Mitigation | | | |

*(Pull these values from `results/results_summary.csv`.)*

Discuss:
- Gap between A and B — how much noise degrades solution quality, and
  whether that gap grows with problem size (a common QAOA/NISQ finding).
- How much of that gap C and D each recover, **and whether the ranking
  between C and D is consistent across all three problem sizes** — a
  mitigation technique that wins at one size but loses at another is a
  weaker claim than one that wins consistently.
- Whether the std across seeds is small relative to the gap between
  configurations (if error bars overlap heavily, say so honestly — that's
  a real finding, not a weakness of the write-up).
- **Efficiency**: extra circuit evaluations each mitigation technique cost
  (ZNE: 3× the circuit runs; readout mitigation: 2^n extra calibration
  circuits, built once per problem size).
- *(Optional, if time allows)*: a paired statistical test (t-test or
  Wilcoxon signed-rank) between C and D's per-seed approximation ratios at
  each size, to report a p-value alongside the mean difference.

## 5. Discussion

- Which mitigation technique performed better here, and a plausible reason
  why (e.g. readout mitigation directly targets a modeled error source;
  ZNE's linear extrapolation may under/overcorrect depending on how well
  the true noise-vs-scale relationship matches a straight line).
- Honest limitations: small qubit count, simulator-only noise model (not
  hardware-validated), noise-model-scaling ZNE simplification, p=1 QAOA
  depth only.
- What would change at larger scale (more qubits, deeper circuits, real
  hardware queue time).

## 6. Conclusion & Future Work

Summarize the headline finding in 2–3 sentences. Future work: real-hardware
validation (IBM Quantum free tier), combining both mitigation techniques
together, scaling to larger graphs, deeper QAOA (p=2+), other mitigation
techniques (probabilistic error cancellation, dynamical decoupling).

## References

*(IEEE numbered `[1]` style or Springer author-year, per your assigned
template — format consistently throughout.)*
