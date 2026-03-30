import networkx as nx


# ======================================================
# FIX #3 — A* HEURISTIC
# Without a heuristic, A* is identical to Dijkstra.
# We use alphabetical character distance between node
# names so A* actually explores differently.
# ======================================================

def astar_heuristic(u, v):
    """
    Heuristic for A*: alphabetical distance between node names.
    Works for single-char nodes (A-Z) and numeric node names.
    """
    try:
        return abs(ord(str(u)[0]) - ord(str(v)[0]))
    except Exception:
        return 0


# ======================================================
# SELECTED ALGORITHM EXECUTION
# FIX #5 — replaced bare except with specific exceptions
# ======================================================

def compute_selected_path(graph, src, dst, algo):
    try:
        if algo == "Dijkstra":
            path = nx.dijkstra_path(graph, src, dst)
            cost = nx.dijkstra_path_length(graph, src, dst)

        elif algo == "Bellman-Ford":
            path = nx.bellman_ford_path(graph, src, dst)
            cost = nx.bellman_ford_path_length(graph, src, dst)

        elif algo == "A*":
            # FIX #3: pass real heuristic so A* behaves differently from Dijkstra
            path = nx.astar_path(
                graph, src, dst,
                heuristic=astar_heuristic
            )
            cost = nx.astar_path_length(
                graph, src, dst,
                heuristic=astar_heuristic
            )

        else:  # Congestion-Aware Dijkstra
            path = nx.dijkstra_path(graph, src, dst, weight="weight")
            cost = nx.dijkstra_path_length(graph, src, dst, weight="weight")

        return path, cost

    # FIX #5: specific exceptions instead of bare except
    except (nx.NetworkXNoPath, nx.NodeNotFound, nx.exception.NetworkXError) as e:
        return None, None


# ======================================================
# MULTIPATH (ECMP)
# FIX #5 — specific exception handling
# ======================================================

def compute_multipath(graph, src, dst):
    try:
        paths = list(
            nx.shortest_simple_paths(graph, src, dst, weight="weight")
        )

        path1 = paths[0]
        path2 = paths[1] if len(paths) > 1 else None

        cost1 = nx.path_weight(graph, path1, weight="weight")
        cost2 = (
            nx.path_weight(graph, path2, weight="weight")
            if path2 else None
        )

        return path1, cost1, path2, cost2

    except (nx.NetworkXNoPath, nx.NodeNotFound, nx.exception.NetworkXError):
        return None, None, None, None


# ======================================================
# BENCHMARK ALL ALGORITHMS
# FIX #3: A* now uses heuristic here too
# FIX #5: specific exception handling
# ======================================================

def compute_all_algorithms(graph, src, dst):

    results = {}

    algorithms = {
        "Dijkstra": lambda: nx.dijkstra_path_length(
            graph, src, dst
        ),
        "Bellman-Ford": lambda: nx.bellman_ford_path_length(
            graph, src, dst
        ),
        "A*": lambda: nx.astar_path_length(
            graph, src, dst,
            heuristic=astar_heuristic   # FIX #3
        ),
        "Congestion-Aware Dijkstra": lambda: nx.dijkstra_path_length(
            graph, src, dst, weight="weight"
        )
    }

    for name, func in algorithms.items():
        try:
            results[name] = round(func(), 2)
        except (nx.NetworkXNoPath, nx.NodeNotFound, nx.exception.NetworkXError):
            results[name] = None

    return results