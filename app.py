from ai.ml_model import predict_best_algorithm, get_model_accuracy
import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import pandas as pd
import networkx as nx
import time

from models.topology_generator import create_topology
from simulation.congestion_engine import apply_congestion
from simulation.failure_engine import disable_link, get_all_edges   # FIX #4
from algorithms.routing_algorithms import (
    compute_selected_path,
    compute_multipath,
    compute_all_algorithms
)
from routing.routing_table import generate_routing_table
from ai.scoring_engine import recommend_algorithm
from utils.export_pdf import generate_pdf

st.set_page_config(layout="wide")
st.title("🚀 Smart Packet Routing Simulator")

# ======================================
# SESSION STATE
# ======================================

if "graph_pos" not in st.session_state:
    st.session_state.graph_pos = None


if "last_congestion" not in st.session_state:
    st.session_state.last_congestion = -1   


if "disabled_edges" not in st.session_state:
    st.session_state.disabled_edges = []

# ======================================
# SIDEBAR — SIMULATION CONTROLS
# ======================================

st.sidebar.header("⚙ Simulation Controls")

topology_choice = st.sidebar.selectbox(
    "Select Network Topology",
    ["Small Network", "Medium Network", "Large Network"]
)

algorithm = st.sidebar.selectbox(
    "Select Routing Algorithm",
    ["Dijkstra", "Bellman-Ford", "A*", "Congestion-Aware Dijkstra"]
)

congestion_level = st.sidebar.slider("Congestion Level", 0, 10, 0)

if st.sidebar.button("🔄 Reset Network"):
    st.session_state.clear()
    st.rerun()

# ======================================
# GRAPH GENERATION
# ======================================

G = create_topology(topology_choice)


if st.session_state.last_congestion != congestion_level:
    apply_congestion(G, congestion_level)
    st.session_state.last_congestion = congestion_level


for u, v in st.session_state.disabled_edges:
    if G.has_edge(u, v):
        G.remove_edge(u, v)


if (
    "graph_pos" not in st.session_state
    or "last_topology" not in st.session_state
    or st.session_state.last_topology != topology_choice
):
    st.session_state.graph_pos = nx.spring_layout(G, seed=42)
    st.session_state.last_topology = topology_choice
    st.session_state.disabled_edges = []   

pos = st.session_state.graph_pos
nodes = list(G.nodes())

source = st.sidebar.selectbox("Source", nodes)
destination = st.sidebar.selectbox("Destination", nodes)

# ======================================
# FIX #4 — LINK FAILURE SIMULATION SIDEBAR
# ======================================

st.sidebar.markdown("---")
st.sidebar.subheader("🔴 Simulate Link Failure")

all_edges = get_all_edges(G)
edge_labels = [f"{u} ↔ {v}" for u, v in all_edges]

if edge_labels:
    edge_to_fail = st.sidebar.selectbox("Select Link to Disable", edge_labels)

    if st.sidebar.button("❌ Fail Selected Link"):
        u, v = edge_to_fail.replace(" ", "").split("↔")
        if (u, v) not in st.session_state.disabled_edges and \
           (v, u) not in st.session_state.disabled_edges:
            st.session_state.disabled_edges.append((u, v))
            disable_link(G, u, v)
            st.sidebar.warning(f"Link {u} ↔ {v} disabled!")
        else:
            st.sidebar.info(f"Link {u} ↔ {v} is already disabled.")

    if st.session_state.disabled_edges:
        st.sidebar.markdown("**Disabled Links:**")
        for u, v in st.session_state.disabled_edges:
            st.sidebar.error(f"✖ {u} ↔ {v}")
else:
    st.sidebar.info("No links available to disable.")

# ======================================
# MAIN EXECUTION
# ======================================

if source != destination:

    col1, col2 = st.columns(2)

    path, cost = compute_selected_path(G, source, destination, algorithm)

    # ======================================
    # GRAPH + ANIMATION
    # ======================================

    with col1:
        st.subheader("🌐 Network Topology")

        def draw_graph(highlight_node=None):
            fig, ax = plt.subplots(figsize=(7, 6))

            edge_colors = [
                cm.Reds(G[u][v]["congestion"] / 10)
                for u, v in G.edges()
            ]

            nx.draw(
                G, pos,
                with_labels=True,
                node_color="lightblue",
                node_size=1500,
                edge_color=edge_colors,
                width=2,
                ax=ax
            )

            edge_labels_map = {
                (u, v): round(G[u][v]["weight"], 2)
                for u, v in G.edges()
            }

            nx.draw_networkx_edge_labels(
                G, pos,
                edge_labels=edge_labels_map,
                font_size=9,
                ax=ax
            )

            if path:
                path_edges = list(zip(path, path[1:]))
                nx.draw_networkx_edges(
                    G, pos,
                    edgelist=path_edges,
                    edge_color="green",
                    width=4,
                    ax=ax
                )

            if highlight_node:
                nx.draw_networkx_nodes(
                    G, pos,
                    nodelist=[highlight_node],
                    node_color="yellow",
                    node_size=2000,
                    ax=ax
                )

            
            sm = plt.cm.ScalarMappable(
                cmap=cm.Reds,
                norm=plt.Normalize(vmin=0, vmax=10)
            )
            sm.set_array([])
            plt.colorbar(sm, ax=ax, label="Congestion Level", shrink=0.7)

            return fig

        placeholder = st.empty()
        placeholder.pyplot(draw_graph())

        if path:
            st.success(f"✅ Selected Path: {' → '.join(path)}")
            st.metric("Path Cost", round(cost, 2))

            if st.button("▶ Animate Packet Flow"):
                for node in path:
                    placeholder.pyplot(draw_graph(highlight_node=node))
                    time.sleep(0.5)
                st.success("Packet Delivered Successfully 🚀")

        else:
            st.error("❌ No Path Found — try re-enabling a failed link or changing topology.")

    # ======================================
    # DASHBOARD + AI + ML
    # ======================================

    with col2:

        st.subheader("📊 Network Dashboard")

        if path:

            delay      = cost * 5
            throughput = max(100 - congestion_level * 5, 10)
            reliability = max(0, 100 - congestion_level * 5)

            k1, k2, k3 = st.columns(3)
            k1.metric("Delay (ms)", round(delay, 2))
            k2.metric("Throughput", throughput)
            k3.metric("Reliability", reliability)

            health_score = (
                throughput * 0.4 +
                reliability * 0.3 +
                max(0, (100 - delay)) * 0.3
            )
            health_score = max(0, min(health_score, 100))

            st.progress(int(health_score))
            st.metric("Overall Health Score", round(health_score, 2))

        # -------------------------
        # Algorithm Comparison
        # -------------------------

        results = compute_all_algorithms(G, source, destination)

        df_results = pd.DataFrame.from_dict(
            results,
            orient="index",
            columns=["Path Cost"]
        )

        st.subheader("📊 Algorithm Comparison")
        st.dataframe(df_results)
        st.bar_chart(df_results)

        # -------------------------
        # AI Recommendation
        # -------------------------

        best_algo, best_score, reason = recommend_algorithm(
            results,
            congestion_level
        )

        if best_algo:
            st.subheader("🧠 AI Recommendation")
            st.success(f"Recommended: {best_algo}")
            st.metric("Performance Score", best_score)
            st.info(f"Reason: {reason}")

        # -------------------------
        # ML Prediction  (FIX #1)
        # -------------------------

        st.markdown("### 🤖 ML-Based Prediction")

        num_nodes = len(G.nodes())

        avg_latency = sum(
            G[u][v]["latency"] for u, v in G.edges()
        ) / len(G.edges())

        avg_bandwidth = sum(
            G[u][v]["bandwidth"] for u, v in G.edges()
        ) / len(G.edges())

        
        ml_prediction, confidence = predict_best_algorithm(
            num_nodes,
            congestion_level,
            avg_latency,
            avg_bandwidth
        )

        st.success(f"ML Model Suggests: **{ml_prediction}**")
        st.caption(f"Model Confidence: {confidence}%")
        st.progress(int(confidence))

        model_acc = get_model_accuracy()
        st.info(
            f"Prediction based on: network size, congestion, latency & bandwidth.\n\n"
            f"Model Accuracy: **{model_acc}%** (RandomForest · 60 training samples)"
        )

    # ======================================
    # MULTIPATH (ECMP)
    # ======================================

    st.markdown("---")
    st.subheader("🔀 Multipath Load Balancing (ECMP)")

    path1, cost1, path2, cost2 = compute_multipath(G, source, destination)

    if path1:
        st.write("Primary Path:", " → ".join(path1), "| Cost:", round(cost1, 2))

    if path2:
        st.write("Secondary Path:", " → ".join(path2), "| Cost:", round(cost2, 2))
        st.metric(
            "Combined Throughput",
            max(100 - congestion_level * 5, 10) * 2
        )
    else:
        st.warning("Multipath not available for current topology/path.")

    # ======================================
    # ROUTING TABLE
    # ======================================

    st.markdown("---")
    st.subheader("📡 Routing Tables")

    routing_tables = generate_routing_table(G)

    selected_node = st.selectbox(
        "Select Node",
        list(routing_tables.keys())
    )

    df_table = pd.DataFrame(
        routing_tables[selected_node],
        columns=["Destination", "Next Hop", "Cost"]
    )

    st.dataframe(df_table)

    # ======================================
    # EXPORT  
    # ======================================

    st.markdown("---")
    st.subheader("📄 Export Report")

    if st.button("Generate PDF"):
        generate_pdf(
            best_algo if best_algo else algorithm,
            source,
            destination,
            path,
            cost,
            results=results,
            congestion_level=congestion_level
        )
        st.success("✅ PDF Generated → routing_report.pdf")