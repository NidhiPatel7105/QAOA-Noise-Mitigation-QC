"""
Readout error mitigation via calibration-matrix inversion.

Idea: prepare every computational basis state |x>, measure it under the
noisy readout, and record how often it is misread as a different
bitstring. This builds a 2^n x 2^n calibration matrix M where
M[measured, prepared] = P(measure "measured" | prepared "prepared").
Given a noisy count distribution v_noisy, the mitigated distribution is
approximately v_mitigated = M^-1 @ v_noisy (via pseudo-inverse, since M
can be ill-conditioned for larger qubit counts).

Cost note: this requires 2^n_qubits calibration circuits, so it only
stays cheap for small qubit counts (fine for the 6-qubit instance in
this project; would need a scalable tensored-calibration approach for
larger systems — mention this in your report's efficiency discussion).
"""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel


def build_calibration_matrix(
    n_qubits: int, noise_model: NoiseModel, shots: int = 4096
) -> np.ndarray:
    """Build the 2^n x 2^n readout calibration matrix under a given noise model."""
    simulator = AerSimulator(noise_model=noise_model)
    dim = 2 ** n_qubits
    cal_matrix = np.zeros((dim, dim))

    for state in range(dim):
        qc = QuantumCircuit(n_qubits, n_qubits)
        bits = format(state, f"0{n_qubits}b")
        for qubit_index, bit in enumerate(reversed(bits)):
            if bit == "1":
                qc.x(qubit_index)
        qc.measure(range(n_qubits), range(n_qubits))

        t_qc = transpile(qc, simulator)
        counts = simulator.run(t_qc, shots=shots).result().get_counts()

        for bitstring, count in counts.items():
            measured_state = int(bitstring, 2)
            cal_matrix[measured_state, state] = count / shots

    return cal_matrix


def mitigate_counts(counts: dict, cal_matrix: np.ndarray, n_qubits: int) -> dict:
    """Apply calibration-matrix inversion to a noisy counts dictionary."""
    dim = 2 ** n_qubits
    shots = sum(counts.values())

    vec = np.zeros(dim)
    for bitstring, count in counts.items():
        vec[int(bitstring, 2)] = count

    mitigated_vec = np.linalg.pinv(cal_matrix) @ vec
    mitigated_vec = np.clip(mitigated_vec, 0, None)  # counts can't be negative
    total = mitigated_vec.sum()
    if total > 0:
        mitigated_vec = mitigated_vec / total * shots

    mitigated_counts = {}
    for state in range(dim):
        if mitigated_vec[state] > 0.5:
            bitstring = format(state, f"0{n_qubits}b")
            mitigated_counts[bitstring] = mitigated_vec[state]
    return mitigated_counts
