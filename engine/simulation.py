
import random

from engine.network import (
    fail_node,
    restore_node,
    fail_link,
    restore_link,
    get_network_status
)

from engine.routing import find_route


def simulate_node_failure(graph, node):
    """Fail a node and measure the resulting network condition."""

    fail_node(graph, node)

    return get_network_status(graph)


def simulate_link_failure(graph, u, v):
    """Fail a link and measure the resulting network condition."""

    fail_link(graph, u, v)

    return get_network_status(graph)


def restore_network_node(graph, node):
    """Restore a failed node."""

    restore_node(graph, node)

    return get_network_status(graph)


def restore_network_link(graph, u, v):
    """Restore a failed link."""

    restore_link(graph, u, v)

    return get_network_status(graph)


def simulate_random_failures(graph, failure_count=1, seed=42):
    """Simulate random node failures."""

    random_generator = random.Random(seed)

    active_nodes = [
        node
        for node, data in graph.nodes(data=True)
        if data.get("active", True)
    ]

    failure_count = min(failure_count, len(active_nodes))

    failed_nodes = random_generator.sample(
        active_nodes,
        failure_count
    )

    for node in failed_nodes:
        fail_node(graph, node)

    return {
        "failed_nodes": failed_nodes,
        "network_status": get_network_status(graph)
    }


def test_network_resilience(graph, source, destination):
    """Evaluate routing before and after network failures."""

    original_route = find_route(
        graph, source, destination, "latency"
    )

    if original_route is None:
        return {
            "initial_route": None,
            "rerouted_route": None,
            "rerouting_successful": False
        }

    # Find active links on the original route.
    path = original_route["path"]

    if len(path) < 2:
        return {
            "initial_route": original_route,
            "rerouted_route": original_route,
            "rerouting_successful": True
        }

    # Temporarily fail the first link in the route.
    failed_link = (path[0], path[1])

    fail_link(graph, *failed_link)

    # Try finding an alternative route.
    alternative_route = find_route(
        graph, source, destination, "latency"
    )

    # Restore the network after the experiment.
    restore_link(graph, *failed_link)

    return {
        "initial_route": original_route,
        "failed_link": failed_link,
        "rerouted_route": alternative_route,
        "rerouting_successful": alternative_route is not None
    }
