
import networkx as nx
import pytest

from engine.routing import (
    calculate_link_cost,
    create_active_graph,
    find_route,
)


def create_test_network():
    """Create a small network with two possible routes."""

    graph = nx.Graph()

    graph.add_nodes_from([
        (0, {"active": True}),
        (1, {"active": True}),
        (2, {"active": True}),
    ])

    graph.add_edge(
        0, 1,
        latency=10,
        bandwidth=100,
        congestion=0,
        active=True
    )

    graph.add_edge(
        1, 2,
        latency=10,
        bandwidth=100,
        congestion=0,
        active=True
    )

    graph.add_edge(
        0, 2,
        latency=50,
        bandwidth=100,
        congestion=0,
        active=True
    )

    return graph


def test_latency_cost():
    data = {"latency": 20, "bandwidth": 100, "congestion": 0.5}

    assert calculate_link_cost(data, "latency") == 20


def test_bandwidth_cost():
    data = {"latency": 20, "bandwidth": 100, "congestion": 0.5}

    assert calculate_link_cost(data, "bandwidth") == 10


def test_balanced_cost():
    data = {"latency": 20, "bandwidth": 100, "congestion": 0.5}

    assert calculate_link_cost(data, "balanced") == 110


def test_unknown_strategy():
    with pytest.raises(ValueError):
        calculate_link_cost({}, "unknown")


def test_shortest_route():
    graph = create_test_network()

    result = find_route(graph, 0, 2, "latency")

    assert result["path"] == [0, 1, 2]
    assert result["hops"] == 2


def test_congestion_changes_route():
    graph = create_test_network()

    normal_route = find_route(graph, 0, 2, "balanced")

    graph[0][1]["congestion"] = 1.0
    graph[1][2]["congestion"] = 1.0

    congested_route = find_route(graph, 0, 2, "balanced")

    assert normal_route["path"] == [0, 1, 2]
    assert congested_route["path"] == [0, 2]


def test_failed_link_is_excluded():
    graph = create_test_network()

    graph[0][1]["active"] = False

    result = find_route(graph, 0, 2, "latency")

    assert result["path"] == [0, 2]


def test_failed_node_is_excluded():
    graph = create_test_network()

    graph.nodes[1]["active"] = False

    result = find_route(graph, 0, 2, "latency")

    assert result["path"] == [0, 2]


def test_unreachable_destination():
    graph = create_test_network()

    graph[0][1]["active"] = False
    graph[0][2]["active"] = False

    result = find_route(graph, 0, 2, "latency")

    assert result is None


def test_inactive_source():
    graph = create_test_network()

    graph.nodes[0]["active"] = False

    result = find_route(graph, 0, 2, "latency")

    assert result is None
