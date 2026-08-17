"""
Runs the full ablation study across MULTIPLE RANDOM SEEDS and MULTIPLE
PROBLEM SIZES, so results support an actual statistical claim (mean ± std)
rather than a single anecdotal number per configuration.

For each qubit count in QUBIT_SIZES:
    - one fixed graph is generated (graph structure held constant so we're
      comparing configurations on the same problem instance)
    - one readout calibration matrix is built (depends only on the noise
      model, not the optimizer seed, so it's reused across all seeds)
    - for each seed in SEEDS, all 4 configurations are run:
        A. Ideal simulator (no noise)
        B. Noisy simulator, no mitigation
        C. Noisy simulator + Zero-Noise Extrapolation (ZNE)
        D. Noisy simulator + Readout Error Mitigation

Outputs:
    results/results_raw.csv      -- every individual (size, seed, config) run
    results/results_summary.csv  -- mean +/- std per (size, config)
    results/comparison_by_size.png  -- grouped bar chart with error bars
    results/scaling_trend.png       -- approx ratio vs. qubit count, per config

Run from the repo root:
    pip install -r requirements.txt
    python experiments/run_experiment.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from problem_generator import generate_maxcut_graph, graph_to_edges
from qaoa_circuit import build_qaoa_circuit
from metrics import brute_force_optimal, approximation_ratio
from noise_models import build_noise_model, scaled_noise_model
from optimizer import run_qaoa
from mitigation.zne import richardson_extrapolate
from mitigation.readout_mitigation import build_calibration_matrix, mitigate_counts

# ---- Config (tune these if your time budget changes) -----------------------
QUBIT_SIZES = [4, 6, 8]          # problem sizes to test the trend across
SEEDS = [1, 2, 3, 4, 5]          # independent statistical trials per config
QAOA_LAYERS = 1
SHOTS = 2048
MAXITER = 60                     # COBYLA iteration cap per optimization run
ZNE_SCALE_FACTORS = [1, 2, 3]
GRAPH_SEED = 42                  # fixes graph structure per size (not varied across seeds)
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
# -----------------------------------------------------------------------------

CONFIG_LABELS = {
    "A": "A: Ideal",
    "B": "B: Noisy (no mitigation)",
    "C": "C: Noisy + ZNE",
    "D": "D: Noisy + Readout Mitigation",
}
CONFIG_COLORS = {
    "A": "#4C72B0",
    "B": "#C44E52",
    "C": "#55A868",
    "D": "#8172B2",
}


def run_one_size(n_qubits: int) -> list[dict]:
    """Run all seeds x all configurations for a single qubit count."""
    print(f"\n=== n_qubits = {n_qubits} ===")
    graph = generate_maxcut_graph(n_nodes=n_qubits, seed=GRAPH_SEED)
    edges = graph_to_edges(graph)
    optimal_cut = brute_force_optimal(n_qubits, edges)
    print(f"  {len(edges)} edges, optimal cut = {optimal_cut}")

    qc, gammas, betas = build_qaoa_circuit(edges, n_qubits, p=QAOA_LAYERS)
    noise_model = build_noise_model()

    # Calibration matrix depends only on the noise model, not the seed —
    # build it once per size and reuse across all seeds.
    print(f"  Building readout calibration matrix ({2**n_qubits} circuits)...")
    t0 = time.time()
    cal_matrix = build_calibration_matrix(n_qubits, noise_model, shots=SHOTS)
    print(f"    done ({time.time()-t0:.1f}s)")

    def apply_readout_mitigation(counts):
        return mitigate_counts(counts, cal_matrix, n_qubits)

    rows = []
    for seed in SEEDS:
        print(f"  -- seed {seed} --")

        # A. Ideal
        _, _, exp_cut = run_qaoa(
            qc, gammas, betas, edges, n_qubits,
            noise_model=None, shots=SHOTS, maxiter=MAXITER, seed=seed,
        )
        rows.append({"n_qubits": n_qubits, "seed": seed, "config": "A",
                      "approx_ratio": approximation_ratio(exp_cut, optimal_cut)})

        # B. Noisy, no mitigation
        _, _, exp_cut = run_qaoa(
            qc, gammas, betas, edges, n_qubits,
            noise_model=noise_model, shots=SHOTS, maxiter=MAXITER, seed=seed,
        )
        rows.append({"n_qubits": n_qubits, "seed": seed, "config": "B",
                      "approx_ratio": approximation_ratio(exp_cut, optimal_cut)})

        # C. Noisy + ZNE
        scale_ratios = []
        for scale in ZNE_SCALE_FACTORS:
            nm = scaled_noise_model(scale)
            _, _, exp_cut = run_qaoa(
                qc, gammas, betas, edges, n_qubits,
                noise_model=nm, shots=SHOTS, maxiter=MAXITER, seed=seed,
            )
            scale_ratios.append(approximation_ratio(exp_cut, optimal_cut))
        ratio_zne, _ = richardson_extrapolate(ZNE_SCALE_FACTORS, scale_ratios)
        ratio_zne = max(0.0, min(1.0, ratio_zne))
        rows.append({"n_qubits": n_qubits, "seed": seed, "config": "C", "approx_ratio": ratio_zne})

        # D. Noisy + Readout Mitigation
        _, _, exp_cut = run_qaoa(
            qc, gammas, betas, edges, n_qubits,
            noise_model=noise_model, shots=SHOTS, maxiter=MAXITER, seed=seed,
            counts_transform=apply_readout_mitigation,
        )
        rows.append({"n_qubits": n_qubits, "seed": seed, "config": "D",
                      "approx_ratio": approximation_ratio(exp_cut, optimal_cut)})

        print(f"    A={rows[-4]['approx_ratio']:.3f}  B={rows[-3]['approx_ratio']:.3f}  "
              f"C={rows[-2]['approx_ratio']:.3f}  D={rows[-1]['approx_ratio']:.3f}")

    return rows


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    overall_t0 = time.time()

    all_rows = []
    for n_qubits in QUBIT_SIZES:
        all_rows.extend(run_one_size(n_qubits))

    raw_df = pd.DataFrame(all_rows)
    raw_df["configuration"] = raw_df["config"].map(CONFIG_LABELS)
    raw_path = os.path.join(RESULTS_DIR, "results_raw.csv")
    raw_df.to_csv(raw_path, index=False)
    print(f"\nSaved raw results ({len(raw_df)} runs) to {raw_path}")

    # --- Summary: mean +/- std per (n_qubits, config) --------------------------
    summary_df = (
        raw_df.groupby(["n_qubits", "config", "configuration"])["approx_ratio"]
        .agg(mean_approx_ratio="mean", std_approx_ratio="std", n_seeds="count")
        .reset_index()
        .sort_values(["n_qubits", "config"])
    )
    summary_path = os.path.join(RESULTS_DIR, "results_summary.csv")
    summary_df.to_csv(summary_path, index=False)
    print(f"Saved summary (mean +/- std) to {summary_path}")
    print("\n" + summary_df.to_string(index=False))

    # --- Plot 1: grouped bar chart per size, with error bars --------------------
    fig, ax = plt.subplots(figsize=(10, 6))
    configs = ["A", "B", "C", "D"]
    n_groups = len(QUBIT_SIZES)
    bar_width = 0.18
    x = np.arange(n_groups)

    for i, cfg in enumerate(configs):
        cfg_df = summary_df[summary_df["config"] == cfg].set_index("n_qubits")
        means = [cfg_df.loc[n, "mean_approx_ratio"] if n in cfg_df.index else np.nan for n in QUBIT_SIZES]
        stds = [cfg_df.loc[n, "std_approx_ratio"] if n in cfg_df.index else 0 for n in QUBIT_SIZES]
        ax.bar(x + i * bar_width, means, bar_width, yerr=stds, capsize=4,
               label=CONFIG_LABELS[cfg], color=CONFIG_COLORS[cfg])

    ax.set_xticks(x + bar_width * 1.5)
    ax.set_xticklabels([f"{n} qubits" for n in QUBIT_SIZES])
    ax.set_ylabel("Approximation Ratio (mean \u00b1 std over "
                  f"{len(SEEDS)} seeds)")
    ax.set_title("QAOA Max-Cut: Noise vs. Mitigation, by Problem Size")
    ax.set_ylim(0, 1.05)
    ax.axhline(1.0, color="gray", linestyle="--", linewidth=1)
    ax.legend()
    plt.tight_layout()
    plot1_path = os.path.join(RESULTS_DIR, "comparison_by_size.png")
    plt.savefig(plot1_path, dpi=150)
    print(f"Saved {plot1_path}")

    # --- Plot 2: scaling trend, one line per config -----------------------------
    fig2, ax2 = plt.subplots(figsize=(8, 6))
    for cfg in configs:
        cfg_df = summary_df[summary_df["config"] == cfg].sort_values("n_qubits")
        ax2.errorbar(
            cfg_df["n_qubits"], cfg_df["mean_approx_ratio"], yerr=cfg_df["std_approx_ratio"],
            marker="o", capsize=4, label=CONFIG_LABELS[cfg], color=CONFIG_COLORS[cfg],
        )
    ax2.set_xlabel("Number of qubits")
    ax2.set_ylabel("Approximation Ratio (mean \u00b1 std)")
    ax2.set_title("QAOA Approximation Ratio vs. Problem Size")
    ax2.set_xticks(QUBIT_SIZES)
    ax2.set_ylim(0, 1.05)
    ax2.legend()
    plt.tight_layout()
    plot2_path = os.path.join(RESULTS_DIR, "scaling_trend.png")
    plt.savefig(plot2_path, dpi=150)
    print(f"Saved {plot2_path}")

    print(f"\nTotal runtime: {time.time()-overall_t0:.1f}s "
          f"({len(QUBIT_SIZES)} sizes x {len(SEEDS)} seeds x 4 configs = "
          f"{len(QUBIT_SIZES)*len(SEEDS)*4} data points)")
    print("\nDone. Use results_summary.csv, comparison_by_size.png, and "
          "scaling_trend.png in your report.")


if __name__ == "__main__":
    main()
