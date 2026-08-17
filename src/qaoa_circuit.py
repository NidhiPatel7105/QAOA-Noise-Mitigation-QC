"""
Builds a parametrized QAOA circuit for the Max-Cut cost Hamiltonian.

Standard QAOA structure, p layers of:
  - cost unitary  exp(-i * gamma * H_C)   (implemented as CX-RZ-CX per edge)
  - mixer unitary exp(-i * beta  * H_B)   (RX on every qubit)
preceded by a uniform superposition (H on every qubit) and followed by
measurement in the computational basis.
"""

from typing import Sequence

from qiskit import QuantumCircuit
from qiskit.circuit import Parameter


def build_qaoa_circuit(
    edges: Sequence[tuple[int, int]],
    n_qubits: int,
    p: int = 1,
) -> tuple[QuantumCircuit, list[Parameter], list[Parameter]]:
    """Build a p-layer QAOA circuit for Max-Cut.

    Args:
        edges: list of (i, j) edges defining the cost Hamiltonian.
        n_qubits: number of qubits (= number of graph nodes).
        p: number of QAOA layers (circuit depth parameter).

    Returns:
        (circuit, gamma_params, beta_params) — the circuit has unbound
        Parameter objects so it can be reused across many optimizer
        iterations via QuantumCircuit.assign_parameters().
    """
    gammas = [Parameter(f"gamma_{layer}") for layer in range(p)]
    betas = [Parameter(f"beta_{layer}") for layer in range(p)]

    qc = QuantumCircuit(n_qubits, n_qubits)

    # Initial uniform superposition
    qc.h(range(n_qubits))

    for layer in range(p):
        # Cost unitary: exp(-i * gamma * Z_i Z_j) for every edge
        for (i, j) in edges:
            qc.cx(i, j)
            qc.rz(2 * gammas[layer], j)
            qc.cx(i, j)

        # Mixer unitary: exp(-i * beta * X) on every qubit
        for q in range(n_qubits):
            qc.rx(2 * betas[layer], q)

    qc.barrier()
    qc.measure(range(n_qubits), range(n_qubits))
    return qc, gammas, betas


if __name__ == "__main__":
    from problem_generator import generate_maxcut_graph, graph_to_edges

    g = generate_maxcut_graph()
    circuit, gammas, betas = build_qaoa_circuit(graph_to_edges(g), g.number_of_nodes(), p=1)
    print(circuit.draw())
