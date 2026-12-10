
import pytest

from engine.network import (
    generate_network,
    get_network_status,
    fail_node,
    restore_node,
    fail_link,
    restore_link,
)


def test_network_generation():
    graph = generate_network(num_nodes=12)

    assert graph.number_of_nodes() == 12

    for node, data in graph.nodes(data=True):
        assert data["active"] is True
        assert data["type"] in ["router", "host"]


def test_network_reproducibility():
    graph1 = generate_network(seed=42)
    graph2 = generate_network(seed=42)

    assert list(graph1.edges()) == list(graph2.edges())

    for u, v in graph1.edges():
        assert graph1[u][v] == graph2[u][v]


def test_node_failure():
    graph = generate_network()

    fail_node(graph, 0)

    assert graph.nodes[0]["active"] is False


def test_node_restoration():
    graph = generate_network()

    fail_node(graph, 0)
    restore_node(graph, 0)

    assert graph.nodes[0]["active"] is True


def test_link_failure():
    graph = generate_network()
    u, v = next(iter(graph.edges()))

    fail_link(graph, u, v)

    assert graph[u][v]["active"] is False


def test_link_restoration():
    graph = generate_network()
    u, v = next(iter(graph.edges()))

    fail_link(graph, u, v)
    restore_link(graph, u, v)

    assert graph[u][v]["active"] is True


def test_network_status_after_node_failure():
    graph = generate_network()

    fail_node(graph, 0)

    status = get_network_status(graph)

    assert status["total_nodes"] == 12
    assert status["active_nodes"] == 11


def test_network_status_after_link_failure():
    graph = generate_network()
    u, v = next(iter(graph.edges()))

    fail_link(graph, u, v)

    status = get_network_status(graph)

    assert status["total_links"] == graph.number_of_edges()
    assert status["active_links"] == graph.number_of_edges() - 1


def test_invalid_node_failure():
    graph = generate_network()

    with pytest.raises(ValueError):
        fail_node(graph, 999)


def test_invalid_link_failure():
    graph = generate_network()

    with pytest.raises(ValueError):
        fail_link(graph, 999, 1000)
