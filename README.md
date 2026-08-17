# Noise-Aware QAOA with Error Mitigation

Ablation study on QAOA (Quantum Approximate Optimization Algorithm) for Max-Cut:
how much does hardware-realistic noise degrade solution quality, and how much
of that degradation can be recovered using error mitigation techniques?

## Configurations compared

| Config | Description |
|---|---|
| A | Ideal (noiseless) simulator — upper bound |
| B | Noisy simulator, no mitigation — baseline |
| C | Noisy simulator + Zero-Noise Extrapolation (ZNE) |
| D | Noisy simulator + Readout Error Mitigation |

Metric: **approximation ratio** = expected cut value / optimal cut value
(found via brute force), for random 3-regular Max-Cut graphs.

Each configuration is run across **multiple random seeds** (default: 5) and
**multiple problem sizes** (default: 4, 6, 8 qubits), so results are reported
as **mean ± std** rather than single-run numbers. This matters because
QAOA's classical optimizer starts from random initial parameters and the
simulator samples with finite shots — a single run can't tell you whether
one configuration is genuinely better or just got a lucky seed. Testing
across sizes also shows whether a pattern (e.g. "ZNE beats readout
mitigation") is a real trend or an artifact of one specific graph.

## Quickest way to run: Colab notebook

Open `notebooks/QAOA_Noise_Mitigation.ipynb` in Google Colab and run all cells
top to bottom. It's fully self-contained (installs its own dependencies) —
no repo setup needed. Recommended for the 8-hour time budget.

## Running the modular version locally / on GitHub

```bash
pip install -r requirements.txt
python experiments/run_experiment.py
```

With the default config (3 sizes × 5 seeds × 4 configs = 60 data points),
expect roughly 15–20 minutes total runtime. This writes:
- `results/results_raw.csv` — every individual (size, seed, config) run
- `results/results_summary.csv` — mean ± std per (size, config)
- `results/comparison_by_size.png` — grouped bar chart with error bars
- `results/scaling_trend.png` — approximation ratio vs. qubit count, per config

Reduce `SEEDS` or `QUBIT_SIZES` at the top of the script if you need it faster.

## Project structure

```
qaoa-noise-mitigation/
├── README.md
├── requirements.txt
├── src/
│   ├── problem_generator.py       # random Max-Cut graph generation
│   ├── qaoa_circuit.py            # parametrized QAOA circuit builder
│   ├── noise_models.py            # depolarizing + readout noise model, ZNE scaling
│   ├── metrics.py                 # cut value, brute-force optimum, approx ratio
│   ├── optimizer.py               # COBYLA outer loop driving the simulator
│   └── mitigation/
│       ├── zne.py                 # Richardson extrapolation to zero noise
│       └── readout_mitigation.py  # calibration-matrix readout correction
├── experiments/
│   └── run_experiment.py          # runs all 4 configurations end-to-end
├── notebooks/
│   └── QAOA_Noise_Mitigation.ipynb  # self-contained Colab version
├── report/
│   └── REPORT_TEMPLATE.md         # IEEE/Springer-structured report skeleton
├── slides/
│   └── SLIDES_OUTLINE.md          # presentation outline
└── results/                       # results.csv + comparison.png land here
```

## Key design choices / simplifications (state these in your report)

- **ZNE via noise-model scaling, not gate folding.** Real hardware ZNE folds
  gates (U → U U†U → ...) since you can't directly turn down a physical
  device's noise. Since this project runs entirely on a simulator, we scale
  the noise model's error rates directly (1x, 2x, 3x) and Richardson-
  extrapolate back to zero — mathematically equivalent in spirit, much
  simpler to implement under a tight time budget.
- **Depolarizing + readout noise model**, not a live IBM hardware calibration
  pull — keeps everything runnable offline / without an IBM Quantum account.
  Error magnitudes (~0.1% 1-qubit, ~1% 2-qubit, ~2% readout) are set in the
  realistic NISQ ballpark.
- **6 qubits, p=1 QAOA layer** — chosen so noisy simulation and the 2^n
  readout calibration matrix both stay fast. Note in "future work" that
  scaling qubit count / QAOA depth is the natural next experiment.

## Reproducibility

All random seeds are fixed (`SEED = 42` for graph generation and initial
QAOA parameters). Record your Qiskit version (`import qiskit; qiskit.__version__`)
in your report for full reproducibility.

## Requirements

```
qiskit>=1.0
qiskit-aer>=0.14
networkx>=3.0
numpy>=1.24
scipy>=1.10
matplotlib>=3.7
pandas>=2.0
```
