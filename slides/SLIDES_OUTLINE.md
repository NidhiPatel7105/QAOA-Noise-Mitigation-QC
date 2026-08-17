# Presentation Outline: Noise-Aware QAOA with Error Mitigation

Aim for 8–10 slides, 5–7 minutes, one speaker per major section.

1. **Title slide** — project title, team names, course/subject.
2. **The problem** — QAOA in one slide: what it does (combinatorial
   optimization via alternating cost/mixer unitaries), why it's a leading
   NISQ-era algorithm.
3. **Why noise matters** — one sentence on decoherence/gate errors, one
   sentence on why mitigation (not full correction) is the practical
   near-term answer.
4. **Our question** — "How much does noise hurt QAOA, and how much can two
   mitigation techniques recover it?" State the 4-configuration ablation
   (Ideal / Noisy / +ZNE / +Readout Mitigation) clearly here.
5. **Method — circuit & problem** — Max-Cut on a 6-qubit graph, show the
   QAOA circuit diagram, briefly explain cost + mixer unitary.
6. **Method — mitigation techniques** — one slide each (or combined) on ZNE
   (noise-scaling + extrapolation) and readout mitigation (calibration
   matrix inversion). Keep to the intuition, not the full math.
7. **Results** — the comparison bar chart is the centerpiece slide. State
   the approximation ratio numbers for all 4 configurations plainly.
8. **Discussion** — which technique recovered more, why, and one honest
   limitation (simulator-only, small qubit count, etc.).
9. **Live demo (if time allows)** — run `experiments/run_experiment.py` or
   the Colab notebook live on one configuration, or show pre-recorded output
   / the saved comparison.png if live execution is too slow for the demo
   slot.
10. **Conclusion & future work** — one-line takeaway + 2–3 future directions
    (real hardware, larger graphs, combined mitigation).

**Demo tip:** if you don't have time to run live, walk through the Colab
notebook cell-by-cell with cached output already shown — just as convincing,
zero live-execution risk during the demo.
