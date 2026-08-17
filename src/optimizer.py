"""
Classical outer-loop optimizer for QAOA: repeatedly binds candidate
(gamma, beta) parameters, runs the circuit on the (possibly noisy)
AerSimulator, and feeds the resulting expected cut value back to a
COBYLA optimizer until convergence or max iterations.

COBYLA is used because it's gradient-free and shot-noise tolerant,
which matters once you're sampling a noisy simulator with a finite
number of shots (a finite-difference gradient would be extremely noisy).
"""

from typing import Callable, Optional

import numpy as np
from qiskit import transpile
from qiskit.circuit import Parameter
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from scipy.optimize import minimize

from metrics import expected_cut_from_counts


def run_qaoa(
    qc,
    gammas: list[Parameter],
    betas: list[Parameter],
    edges,
    n_qubits: int,
    noise_model: Optional[NoiseModel] = None,
    shots: int = 2048,
    maxiter: int = 60,
    seed: int = 7,
    counts_transform: Optional[Callable[[dict], dict]] = None,
):
    """Run the full QAOA optimization loop.

    Args:
        qc: parametrized QAOA circuit (from qaoa_circuit.build_qaoa_circuit).
        gammas, betas: the circuit's Parameter lists.
        edges: Max-Cut edge list.
        n_qubits: number of qubits.
        noise_model: qiskit_aer NoiseModel, or None for an ideal simulator.
        shots: measurement shots per circuit evaluation.
        maxiter: COBYLA iteration budget (keep this LOW — each iteration
            is a full circuit simulation, and with a tight time budget
            you want this to finish in seconds, not minutes).
        seed: RNG seed for the initial parameter guess.
        counts_transform: optional function applied to raw counts before
            scoring, e.g. a readout-error-mitigation correction step.

    Returns:
        (optimizer_result, final_counts, final_approx_cut)
    """
    simulator = AerSimulator(noise_model=noise_model) if noise_model else AerSimulator()
    p = len(gammas)
    rng = np.random.default_rng(seed)

    def bind(params):
        bind_dict = {}
        for i in range(p):
            bind_dict[gammas[i]] = params[i]
            bind_dict[betas[i]] = params[p + i]
        return qc.assign_parameters(bind_dict)

    def run_circuit(bound_qc):
        t_qc = transpile(bound_qc, simulator)
        # seed_simulator is tied to `seed` so results are reproducible per
        # (seed, configuration) pair, but vary across seeds — this is what
        # lets repeated runs at different seeds serve as independent
        # statistical trials rather than identical copies of one run.
        counts = simulator.run(t_qc, shots=shots, seed_simulator=seed).result().get_counts()
        if counts_transform is not None:
            counts = counts_transform(counts)
        return counts

    def objective(params):
        counts = run_circuit(bind(params))
        exp_cut = expected_cut_from_counts(counts, edges, n_qubits)
        return -exp_cut  # COBYLA minimizes; we want to maximize cut value

    x0 = rng.uniform(0, np.pi, 2 * p)
    result = minimize(objective, x0, method="COBYLA", options={"maxiter": maxiter})

    final_counts = run_circuit(bind(result.x))
    final_exp_cut = expected_cut_from_counts(final_counts, edges, n_qubits)

    return result, final_counts, final_exp_cut
