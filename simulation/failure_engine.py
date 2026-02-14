def disable_link(G, node1, node2):
    """
    Removes an edge from graph to simulate link failure.
    """
    if G.has_edge(node1, node2):
        G.remove_edge(node1, node2)
        return True
    return False


def get_all_edges(G):
    """
    Returns list of edges for selection in UI.
    """
    return list(G.edges())
