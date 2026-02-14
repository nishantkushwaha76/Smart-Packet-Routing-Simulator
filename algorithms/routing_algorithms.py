import networkx as nx


# ======================================================
# SELECTED ALGORITHM EXECUTION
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
            path = nx.astar_path(graph, src, dst)
            cost = nx.astar_path_length(graph, src, dst)

        else:  # Congestion-Aware
            path = nx.dijkstra_path(graph, src, dst, weight="weight")
            cost = nx.dijkstra_path_length(graph, src, dst, weight="weight")

        return path, cost

    except:
        return None, None


# ======================================================
# MULTIPATH (ECMP)
# ======================================================

def compute_multipath(graph, src, dst):
    try:
        paths = list(nx.shortest_simple_paths(graph, src, dst, weight="weight"))

        path1 = paths[0]
        path2 = paths[1] if len(paths) > 1 else None

        cost1 = nx.path_weight(graph, path1, weight="weight")
        cost2 = nx.path_weight(graph, path2, weight="weight") if path2 else None

        return path1, cost1, path2, cost2

    except:
        return None, None, None, None


# ======================================================
# BENCHMARK ALL ALGORITHMS
# ======================================================

def compute_all_algorithms(graph, src, dst):

    results = {}

    algorithms = {
        "Dijkstra": lambda: nx.dijkstra_path_length(graph, src, dst),
        "Bellman-Ford": lambda: nx.bellman_ford_path_length(graph, src, dst),
        "A*": lambda: nx.astar_path_length(graph, src, dst),
        "Congestion-Aware Dijkstra":
            lambda: nx.dijkstra_path_length(graph, src, dst, weight="weight")
    }

    for name, func in algorithms.items():
        try:
            results[name] = func()
        except:
            results[name] = None

    return results
