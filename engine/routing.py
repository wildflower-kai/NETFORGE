
import networkx as nx


def calculate_link_cost(data, strategy="latency"):
    """Calculate the cost of traversing a network link."""

    latency = data.get("latency", 1)
    bandwidth = max(data.get("bandwidth", 1), 1)
    congestion = data.get("congestion", 0)

    if strategy == "latency":
        return latency

    elif strategy == "bandwidth":
        return 1000 / bandwidth

    elif strategy == "balanced":
        return latency + (1000 / bandwidth) + (congestion * 160)

    else:
        raise ValueError(f"Unknown routing strategy: {strategy}")


def create_active_graph(graph, strategy="latency"):
    """Create a graph containing only operational nodes and links."""

    active_graph = nx.Graph()

    for node, data in graph.nodes(data=True):
        if data.get("active", True):
            active_graph.add_node(node, **data)

    for u, v, data in graph.edges(data=True):
        if (
            data.get("active", True)
            and graph.nodes[u].get("active", True)
            and graph.nodes[v].get("active", True)
        ):
            active_graph.add_edge(
                u,
                v,
                **data,
                weight=calculate_link_cost(data, strategy)
            )

    return active_graph


def find_route(graph, source, destination, strategy="latency"):
    """Find the lowest-cost operational route using Dijkstra's algorithm."""

    active_graph = create_active_graph(graph, strategy)

    if source not in active_graph or destination not in active_graph:
        return None

    try:
        path = nx.shortest_path(
            active_graph,
            source=source,
            target=destination,
            weight="weight",
            method="dijkstra"
        )

        total_cost = nx.shortest_path_length(
            active_graph,
            source=source,
            target=destination,
            weight="weight",
            method="dijkstra"
        )

        return {
            "path": path,
            "total_cost": round(total_cost, 2),
            "strategy": strategy,
            "hops": len(path) - 1
        }

    except nx.NetworkXNoPath:
        return None


def compare_routing_strategies(graph, source, destination):
    """Compare three routing strategies for identical endpoints."""

    strategies = ["latency", "bandwidth", "balanced"]
    results = {}

    for strategy in strategies:
        results[strategy] = find_route(
            graph, source, destination, strategy
        )

    return results
