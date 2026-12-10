
import networkx as nx
import random


def generate_network(
    num_nodes=12,
    connection_probability=0.3,
    seed=42
):
    """Generate a reproducible simulated computer network."""

    random.seed(seed)

    graph = nx.erdos_renyi_graph(
        n=num_nodes,
        p=connection_probability,
        seed=seed
    )

    # Ensure every link has realistic network properties.
    for u, v in graph.edges():
        graph[u][v]["latency"] = round(
            random.uniform(1, 50), 2
        )
        graph[u][v]["bandwidth"] = random.randint(
            10, 1000
        )
        graph[u][v]["congestion"] = round(
            random.uniform(0, 0.5), 2
        )
        graph[u][v]["active"] = True

    # Initialize node status.
    for node in graph.nodes():
        graph.nodes[node]["active"] = True
        graph.nodes[node]["type"] = (
            "router" if node % 3 == 0 else "host"
        )

    return graph


def get_network_status(graph):
    """Return basic network health statistics."""

    active_nodes = [
        node for node, data in graph.nodes(data=True)
        if data.get("active", True)
    ]

    active_edges = [
        (u, v)
        for u, v, data in graph.edges(data=True)
        if data.get("active", True)
        and graph.nodes[u].get("active", True)
        and graph.nodes[v].get("active", True)
    ]

    active_graph = nx.Graph()
    active_graph.add_nodes_from(active_nodes)
    active_graph.add_edges_from(active_edges)

    return {
        "total_nodes": graph.number_of_nodes(),
        "active_nodes": len(active_nodes),
        "total_links": graph.number_of_edges(),
        "active_links": len(active_edges),
        "connected_components": (
            nx.number_connected_components(active_graph)
            if active_nodes else 0
        ),
        "is_connected": (
            nx.is_connected(active_graph)
            if active_nodes else False
        )
    }


def fail_node(graph, node):
    """Simulate a node failure."""

    if node not in graph:
        raise ValueError(f"Node {node} does not exist.")

    graph.nodes[node]["active"] = False


def restore_node(graph, node):
    """Restore a failed node."""

    if node not in graph:
        raise ValueError(f"Node {node} does not exist.")

    graph.nodes[node]["active"] = True


def fail_link(graph, u, v):
    """Simulate a network link failure."""

    if not graph.has_edge(u, v):
        raise ValueError(f"Link {u}-{v} does not exist.")

    graph[u][v]["active"] = False


def restore_link(graph, u, v):
    """Restore a failed network link."""

    if not graph.has_edge(u, v):
        raise ValueError(f"Link {u}-{v} does not exist.")

    graph[u][v]["active"] = True
