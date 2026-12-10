
import streamlit as st
import networkx as nx
import plotly.graph_objects as go

from engine.network import (
    generate_network,
    get_network_status,
    fail_node,
    restore_node,
    fail_link,
    restore_link
)

from engine.routing import (
    find_route,
    compare_routing_strategies
)

from engine.simulation import (
    simulate_random_failures,
    test_network_resilience
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="NETFORGE | Network Intelligence",
    page_icon="🌐",
    layout="wide"
)


# ==================================================
# SESSION STATE
# ==================================================


if "graph" not in st.session_state:
    st.session_state.graph = generate_network()

if "simulation_log" not in st.session_state:
    st.session_state.simulation_log = []

if "active_route" not in st.session_state:
    st.session_state.active_route = None

if "routing_history" not in st.session_state:
    st.session_state.routing_history = []

if "route_invalidated" not in st.session_state:
    st.session_state.route_invalidated = False
    st.session_state.auto_rerouted = False

if "auto_rerouted" not in st.session_state:
    st.session_state.auto_rerouted = False

graph = st.session_state.graph


# Validate and automatically reroute after network failures
if st.session_state.active_route:

    path = st.session_state.active_route.get("path", [])

    nodes_are_active = (
        bool(path)
        and all(
            graph.has_node(node)
            and graph.nodes[node].get("active", True)
            for node in path
        )
    )

    links_are_active = all(
        graph.has_edge(u, v)
        and graph.edges[u, v].get("active", True)
        for u, v in zip(path, path[1:])
    )

    if not nodes_are_active or not links_are_active:

        # Preserve the original connection details
        original_source = st.session_state.get("selected_route_source")
        original_destination = st.session_state.get("selected_route_destination")
        original_strategy = st.session_state.get("selected_route_strategy")

        # Find an alternative route
        replacement_route = None

        if (
            original_source is not None
            and original_destination is not None
            and original_strategy is not None
        ):
            replacement_route = find_route(
                graph,
                original_source,
                original_destination,
                original_strategy
            )

        if replacement_route:

            st.session_state.active_route = replacement_route
            st.session_state.route_invalidated = False
            st.session_state.auto_rerouted = True

            st.session_state.simulation_log.append(
                "Automatic rerouting successful: "
                f"{original_source} → {original_destination}"
            )

        else:

            st.session_state.active_route = None
            st.session_state.route_invalidated = True
            st.session_state.auto_rerouted = False

            st.session_state.simulation_log.append(
                "Automatic rerouting failed: "
                "No operational alternative route exists."
            )



# ==================================================
# HEADER
# ==================================================

st.title("🌐 NETFORGE")

st.markdown(
    """
    **Network Failure & Resilience Intelligence Simulator**

    Explore network infrastructure, simulate failures,
    evaluate routing strategies and investigate network resilience.
    """
)

st.divider()


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("Control Center")

if st.sidebar.button("Reset Network", use_container_width=True):

    st.session_state.graph = generate_network()
    st.session_state.simulation_log = []

    # Clear routing state
    st.session_state.active_route = None
    st.session_state.route_invalidated = False
    st.session_state.auto_rerouted = False

    # Clear saved route details
    st.session_state.selected_route_source = None
    st.session_state.selected_route_destination = None
    st.session_state.selected_route_strategy = None

    st.rerun()

st.sidebar.divider()

st.sidebar.subheader("Network Configuration")

node_count = st.sidebar.slider(
    "Number of Nodes",
    6, 30, 12
)

connection_probability = st.sidebar.slider(
    "Connection Density",
    0.1, 0.8, 0.3, 0.05
)

if st.sidebar.button("Generate New Network", use_container_width=True):
    st.session_state.graph = generate_network(
        num_nodes=node_count,
        connection_probability=connection_probability
    )
    st.session_state.simulation_log = []
    st.rerun()



# ==================================================
# NETWORK HEALTH
# ==================================================

status = get_network_status(graph)

st.subheader("Network Health")

node_availability = (
    status["active_nodes"] / status["total_nodes"] * 100
    if status["total_nodes"] > 0 else 0
)

link_availability = (
    status["active_links"] / status["total_links"] * 100
    if status["total_links"] > 0 else 0
)

c1, c2, c3 = st.columns(3)

c1.metric("Total Nodes", status["total_nodes"])
c2.metric("Active Nodes", status["active_nodes"])
c3.metric("Node Availability", f"{node_availability:.1f}%")

c4, c5, c6 = st.columns(3)

c4.metric("Total Links", status["total_links"])
c5.metric("Active Links", status["active_links"])
c6.metric("Link Availability", f"{link_availability:.1f}%")

if status["is_connected"]:
    st.success("Network Status: Connected")
else:
    st.error("Network Status: Disconnected")

st.divider()




# ==================================================
# NETWORK TOPOLOGY
# ==================================================

st.subheader("Network Topology")

positions = nx.spring_layout(graph, seed=42)

figure = go.Figure()


# Separate active, failed, and selected-route links
active_edge_x = []
active_edge_y = []

failed_edge_x = []
failed_edge_y = []

route_edge_x = []
route_edge_y = []

# Get the currently selected route
active_route = st.session_state.active_route

route_path = (
    active_route.get("path", [])
    if active_route
    else []
)

route_edges = {
    frozenset((u, v))
    for u, v in zip(route_path, route_path[1:])
}

for u, v, data in graph.edges(data=True):

    x0, y0 = positions[u]
    x1, y1 = positions[v]

    edge_key = frozenset((u, v))

    if not data.get("active", True):

        failed_edge_x.extend([x0, x1, None])
        failed_edge_y.extend([y0, y1, None])

    elif (
        edge_key in route_edges
        and graph.nodes[u].get("active", True)
        and graph.nodes[v].get("active", True)
    ):

        route_edge_x.extend([x0, x1, None])
        route_edge_y.extend([y0, y1, None])

    else:

        active_edge_x.extend([x0, x1, None])
        active_edge_y.extend([y0, y1, None])


# Active links
figure.add_trace(
    go.Scatter(
        x=active_edge_x,
        y=active_edge_y,
        mode="lines",
        line=dict(width=1.8, color="#64748b"),
        name="Active Link",
        hoverinfo="skip"
    )
)

# Failed links
figure.add_trace(
    go.Scatter(
        x=failed_edge_x,
        y=failed_edge_y,
        mode="lines",
        line=dict(
            width=3,
            color="#ef4444",
            dash="dash"
        ),
        name="Failed Link",
        hoverinfo="skip"
    )
)

# Selected route
figure.add_trace(
    go.Scatter(
        x=route_edge_x,
        y=route_edge_y,
        mode="lines",
        line=dict(
            width=4,
            color="#38bdf8"
        ),
        name="Selected Route",
        hoverinfo="skip"
    )
)


# Node information
node_x = []
node_y = []
node_colors = []
node_text = []

route_source = route_path[0] if route_path else None
route_destination = route_path[-1] if route_path else None

for node, data in graph.nodes(data=True):

    x, y = positions[node]

    node_x.append(x)
    node_y.append(y)

    active = data.get("active", True)

    if not active:
        node_color = "#ef4444"
        node_status = "Failed"

    elif node == route_source:
        node_color = "#2563eb"
        node_status = "Route Source"

    elif node == route_destination:
        node_color = "#f59e0b"
        node_status = "Route Destination"

    else:
        node_color = "#22c55e"
        node_status = "Operational"

    node_colors.append(node_color)

    node_text.append(
        f"Node: {node}<br>"
        f"Type: {data.get('type', 'unknown')}<br>"
        f"Status: {node_status}"
    )


# Draw nodes
figure.add_trace(
    go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=[str(node) for node in graph.nodes()],
        textposition="top center",
        hovertext=node_text,
        hoverinfo="text",
        name="Network Node",
        marker=dict(
            size=24,
            color=node_colors,
            line=dict(width=2, color="white")
        )
    )
)



# Visualization layout
figure.update_layout(
    title=dict(
        text="Live Network Topology",
        font=dict(size=18, color="#f8fafc")
    ),
    height=600,
    showlegend=True,
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        font=dict(color="#e2e8f0")
    ),
    margin=dict(l=10, r=10, t=70, b=10),
    xaxis=dict(visible=False),
    yaxis=dict(visible=False),
    plot_bgcolor="#0f172a",
    paper_bgcolor="#0f172a",
    font=dict(color="#f8fafc")
)

st.plotly_chart(
    figure,
    use_container_width=True
)

st.caption(
    "Green: Operational Node | "
    "Blue: Route Source / Selected Route | "
    "Amber: Route Destination | "
    "Red: Failed Node | "
    "Grey: Active Link | "
    "Red dashed: Failed Link"
)

st.divider()


# ==================================================
# ROUTING INTELLIGENCE
# ==================================================

st.subheader("Routing Intelligence")

available_nodes = list(graph.nodes())

col1, col2, col3 = st.columns(3)

with col1:
    source = st.selectbox(
        "Source Node",
        available_nodes,
        index=0,
        key="route_source"
    )

with col2:
    destination = st.selectbox(
        "Destination Node",
        available_nodes,
        index=len(available_nodes) - 1,
        key="route_destination"
    )

with col3:
    strategy = st.selectbox(
        "Routing Strategy",
        ["latency", "bandwidth", "balanced"]
    )


if st.button("Calculate Optimal Route"):

    result = find_route(
        graph,
        source,
        destination,
        strategy
    )

    st.session_state.active_route = result

    st.session_state.selected_route_source = source
    st.session_state.selected_route_destination = destination
    st.session_state.selected_route_strategy = strategy

    st.session_state.route_invalidated = False
    st.session_state.auto_rerouted = False

    if result:
        st.session_state.routing_history.append({
            "source": source,
            "destination": destination,
            "strategy": strategy,
            "cost": result["total_cost"],
            "hops": result["hops"]
        })

    st.rerun()


result = st.session_state.active_route
if st.session_state.auto_rerouted:
    st.success(
        "Automatic rerouting successful! "
        "An alternative operational route is now active."
    )
if st.session_state.route_invalidated:

    st.warning(
        "The previously selected route is no longer operational. "
        "A network failure affected one or more route components. "
        "Please calculate a new route."
    )

if result:

    st.success("Route successfully calculated.")

    st.markdown(
        f"**Path:** {' → '.join(map(str, result['path']))}"
    )

    st.markdown(
        f"**Total Cost:** {result['total_cost']}"
    )

    st.markdown(
        f"**Hops:** {result['hops']}"
    )

elif result is None:
    st.info("Select your source and destination, then calculate a route.")

# ==================================================
# ROUTING STRATEGY COMPARISON
# ==================================================

st.divider()

st.subheader("Routing Strategy Comparison")

if st.button("Compare All Strategies"):

    comparison = compare_routing_strategies(
        graph,
        source,
        destination
    )

    for name, result in comparison.items():

        if result:

            st.markdown(
                f"**{name.title()}**"
            )

            st.markdown(
                f"Path: {' → '.join(map(str, result['path']))}"
            )

            st.markdown(
                f"Cost: {result['total_cost']} | "
                f"Hops: {result['hops']}"
            )

        else:
            st.warning(
                f"{name.title()}: No available route"
            )


# ==================================================
# FAILURE SIMULATION
# ==================================================

st.divider()

st.subheader("Failure Simulation")

tab1, tab2, tab3 = st.tabs(
    ["Node Failure", "Link Failure", "Random Failures"]
)


# NODE FAILURE

with tab1:

    selected_node = st.selectbox(
        "Select Node",
        available_nodes,
        key="failure_node"
    )

    col1, col2 = st.columns(2)

    if col1.button("Fail Node"):

        if graph.nodes[selected_node].get("active", True):

            fail_node(graph, selected_node)

            st.session_state.simulation_log.append(
                f"Node {selected_node} failed."
            )

            st.rerun()

        else:
            st.warning("This node is already failed.")


    if col2.button("Restore Node"):

        if not graph.nodes[selected_node].get("active", True):

            restore_node(graph, selected_node)

            st.session_state.simulation_log.append(
                f"Node {selected_node} restored."
            )

            st.rerun()

        else:
            st.info("This node is already active.")


# LINK FAILURE

with tab2:

    available_links = list(graph.edges())

    if available_links:

        selected_link = st.selectbox(
            "Select Link",
            available_links,
            format_func=lambda edge: f"{edge[0]} ↔ {edge[1]}",
            key="failure_link"
        )

        col1, col2 = st.columns(2)

        if col1.button("Fail Link"):

            if graph[selected_link[0]][selected_link[1]].get("active", True):

                fail_link(graph, *selected_link)

                st.session_state.simulation_log.append(
                    f"Link {selected_link} failed."
                )

                st.rerun()

            else:
                st.warning("This link is already failed.")


        if col2.button("Restore Link"):

            if not graph[selected_link[0]][selected_link[1]].get("active", True):

                restore_link(graph, *selected_link)

                st.session_state.simulation_log.append(
                    f"Link {selected_link} restored."
                )

                st.rerun()

            else:
                st.info("This link is already active.")

    else:
        st.info("No links available.")


# RANDOM FAILURES

with tab3:

    failure_count = st.slider(
        "Number of random node failures",
        min_value=1,
        max_value=max(1, status["active_nodes"]),
        value=1
    )

    if st.button("Run Random Failure Simulation"):

        result = simulate_random_failures(
            graph,
            failure_count
        )

        st.session_state.simulation_log.append(
            f"Random failures: {result['failed_nodes']}"
        )

        st.rerun()

# ==================================================
# TRAFFIC & CONGESTION CONTROL
# ==================================================

st.divider()

st.subheader("Traffic & Congestion Control")

st.markdown(
    "Adjust network link congestion to simulate changing "
    "traffic conditions and observe their impact on routing."
)

congestion_links = list(graph.edges())

if congestion_links:

    selected_congestion_link = st.selectbox(
        "Select Link for Congestion Control",
        congestion_links,
        format_func=lambda edge: f"{edge[0]} <-> {edge[1]}",
        key="congestion_link"
    )

    current_congestion = graph[
        selected_congestion_link[0]
    ][
        selected_congestion_link[1]
    ].get("congestion", 0)

    st.metric(
        "Current Congestion",
        f"{current_congestion * 100:.1f}%"
    )
    new_congestion = st.slider(
        "Adjust Congestion Level",
        min_value=0,
        max_value=100,
        value=int(current_congestion * 100),
        step=5,
        key="congestion_slider"
    )

    col1, col2 = st.columns(2)

    if col1.button("Apply Congestion", use_container_width=True):

        graph[
            selected_congestion_link[0]
        ][
            selected_congestion_link[1]
        ]["congestion"] = new_congestion / 100

        st.session_state.simulation_log.append(
            f"Congestion on link {selected_congestion_link} "
            f"set to {new_congestion}%."
        )

        st.rerun()

    if col2.button("Restore Normal Traffic", use_container_width=True):

        graph[
            selected_congestion_link[0]
        ][
            selected_congestion_link[1]
        ]["congestion"] = 0

        st.session_state.simulation_log.append(
            f"Normal traffic restored on link {selected_congestion_link}."
        )

        st.rerun()
# ==================================================
# RESILIENCE EXPERIMENT
# ==================================================

st.divider()

st.subheader("Network Resilience Experiment")

st.markdown(
    "Test whether NETFORGE can find an alternative route "
    "after a link on the original route fails."
)

res_col1, res_col2 = st.columns(2)

with res_col1:
    experiment_source = st.selectbox(
        "Experiment Source",
        available_nodes,
        index=0,
        key="experiment_source"
    )

with res_col2:
    experiment_destination = st.selectbox(
        "Experiment Destination",
        available_nodes,
        index=len(available_nodes) - 1,
        key="experiment_destination"
    )


if st.button("Run Resilience Experiment"):

    result = test_network_resilience(
        graph,
        experiment_source,
        experiment_destination
    )

    if result["initial_route"] is None:

        st.error("No initial route exists.")

    elif result.get("failed_link") is None:

        st.info("No link failure was required for this experiment.")

    else:

        st.markdown(
            f"**Original Route:** "
            f"{' → '.join(map(str, result['initial_route']['path']))}"
        )

        st.markdown(
            f"**Failed Link:** {result['failed_link']}"
        )

        if result["rerouted_route"]:

            st.success("Alternative route found.")

            st.markdown(
                f"**Alternative Route:** "
                f"{' → '.join(map(str, result['rerouted_route']['path']))}"
            )

            st.markdown(
                f"**New Cost:** {result['rerouted_route']['total_cost']}"
            )

        else:
            st.error("No alternative route exists.")


# ==================================================
# ACTIVITY LOG
# ==================================================

st.divider()

st.subheader("Simulation Activity Log")

if st.session_state.simulation_log:

    for event in reversed(st.session_state.simulation_log):

        st.markdown(f"- {event}")

else:

    st.info("No simulation events recorded yet.")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "NETFORGE | Network Failure & Resilience Intelligence Simulator"
)
