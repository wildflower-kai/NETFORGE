
import networkx as nx

from engine.network import generate_network
from engine.simulation import (
    simulate_node_failure,
    simulate_link_failure,
    restore_network_node,
    restore_network_link,
    simulate_random_failures,
    test_network_resilience as run_network_resilience,
)


def create_test_network():
    graph = nx.Graph()

    graph.add_nodes_from([
        (0, {"active": True}),
        (1, {"active": True}),
        (2, {"active": True}),
    ])

    graph.add_edge(0, 1, latency=10, bandwidth=100,
                   congestion=0, active=True)

    graph.add_edge(1, 2, latency=10, bandwidth=100,
                   congestion=0, active=True)

    graph.add_edge(0, 2, latency=50, bandwidth=100,
                   congestion=0, active=True)

    return graph


def test_simulate_node_failure():
    graph = generate_network()

    status = simulate_node_failure(graph, 0)

    assert graph.nodes[0]["active"] is False
    assert status["active_nodes"] == 11


def test_simulate_link_failure():
    graph = generate_network()
    u, v = next(iter(graph.edges()))

    status = simulate_link_failure(graph, u, v)

    assert graph[u][v]["active"] is False
    assert status["active_links"] == graph.number_of_edges() - 1


def test_restore_network_node():
    graph = generate_network()

    simulate_node_failure(graph, 0)
    status = restore_network_node(graph, 0)

    assert graph.nodes[0]["active"] is True
    assert status["active_nodes"] == 12


def test_restore_network_link():
    graph = generate_network()
    u, v = next(iter(graph.edges()))

    simulate_link_failure(graph, u, v)
    status = restore_network_link(graph, u, v)

    assert graph[u][v]["active"] is True
    assert status["active_links"] == graph.number_of_edges()


def test_random_failures():
    graph = generate_network()

    result = simulate_random_failures(
        graph, failure_count=3, seed=42
    )

    assert len(result["failed_nodes"]) == 3
    assert result["network_status"]["active_nodes"] == 9


def test_random_failures_are_reproducible():
    graph1 = generate_network()
    graph2 = generate_network()

    result1 = simulate_random_failures(
        graph1, failure_count=3, seed=42
    )

    result2 = simulate_random_failures(
        graph2, failure_count=3, seed=42
    )

    assert result1["failed_nodes"] == result2["failed_nodes"]


def test_resilience_experiment_with_alternative_route():
    graph = create_test_network()

    result = run_network_resilience(graph, 0, 2)

    assert result["initial_route"]["path"] == [0, 1, 2]
    assert result["rerouting_successful"] is True
    assert result["rerouted_route"] is not None


def test_resilience_experiment_restores_link():
    graph = create_test_network()

    result = run_network_resilience(graph, 0, 2)

    u, v = result["failed_link"]

    assert graph[u][v]["active"] is True


def test_resilience_experiment_without_alternative():
    graph = nx.Graph()

    graph.add_nodes_from([
        (0, {"active": True}),
        (1, {"active": True}),
    ])

    graph.add_edge(
        0, 1,
        latency=10,
        bandwidth=100,
        congestion=0,
        active=True
    )

    result = run_network_resilience(graph, 0, 1)

    assert result["rerouting_successful"] is False
    assert result["rerouted_route"] is None
    assert graph[0][1]["active"] is True
