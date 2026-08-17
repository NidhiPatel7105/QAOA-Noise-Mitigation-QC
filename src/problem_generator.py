"""
Generates the combinatorial optimization problem instance (Max-Cut on a
random 3-regular graph) that QAOA will be run against.

Kept deliberately small (default 6 nodes) so that:
  - noisy simulation stays fast enough to run several configurations
    within a short time budget
  - the optimal cut can be found exactly via brute force, giving a clean
    ground truth for the approximation-ratio metric
"""

import networkx as nx


def generate_maxcut_graph(n_nodes: int = 6, degree: int = 3, seed: int = 42) -> nx.Graph:
    """Generate a random d-regular graph to use as the Max-Cut instance.

    Args:
        n_nodes: number of graph nodes / qubits.
        degree: regular graph degree (n_nodes * degree must be even).
        seed: RNG seed, fixed by default for reproducibility across the team.

    Returns:
        networkx.Graph
    """
    if (n_nodes * degree) % 2 != 0:
        raise ValueError("n_nodes * degree must be even for a d-regular graph.")
    return nx.random_regular_graph(degree, n_nodes, seed=seed)


def graph_to_edges(graph: nx.Graph) -> list[tuple[int, int]]:
    """Return the graph's edges as a plain list of (i, j) tuples."""
    return list(graph.edges())


if __name__ == "__main__":
    g = generate_maxcut_graph()
    print(f"Nodes: {g.number_of_nodes()}, Edges: {g.number_of_edges()}")
    print("Edge list:", graph_to_edges(g))
