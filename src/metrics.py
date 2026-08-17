"""
Metrics for evaluating QAOA output quality against the Max-Cut objective.
"""

import itertools
from typing import Sequence


def cut_value(bits: Sequence[int], edges: Sequence[tuple[int, int]]) -> int:
    """Number of edges cut by a given bipartition (bitstring)."""
    return sum(1 for (i, j) in edges if bits[i] != bits[j])


def brute_force_optimal(n_qubits: int, edges: Sequence[tuple[int, int]]) -> int:
    """Exact optimal cut value via brute force (fine for <= ~20 qubits)."""
    best = 0
    for bits in itertools.product([0, 1], repeat=n_qubits):
        best = max(best, cut_value(bits, edges))
    return best


def expected_cut_from_counts(
    counts: dict, edges: Sequence[tuple[int, int]], n_qubits: int
) -> float:
    """Shot-weighted average cut value from a Qiskit counts dictionary.

    Qiskit bitstrings are little-endian relative to qubit index
    (rightmost character = qubit 0), so we reverse before indexing.
    """
    total_shots = sum(counts.values())
    if total_shots == 0:
        return 0.0
    exp_val = 0.0
    for bitstring, count in counts.items():
        bits = [int(b) for b in bitstring[::-1]]
        exp_val += cut_value(bits, edges) * count
    return exp_val / total_shots


def approximation_ratio(expected_cut: float, optimal_cut: int) -> float:
    """Standard QAOA quality metric: expected_cut / optimal_cut, in [0, 1]."""
    if optimal_cut == 0:
        return 0.0
    return expected_cut / optimal_cut
