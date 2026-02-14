import networkx as nx

def generate_routing_table(graph):
    routing_tables = {}

    for node in graph.nodes():
        table = []
        for dest in graph.nodes():
            if node != dest:
                try:
                    path = nx.dijkstra_path(graph, node, dest, weight="weight")
                    cost = nx.dijkstra_path_length(graph, node, dest, weight="weight")
                    next_hop = path[1]
                    table.append((dest, next_hop, cost))
                except:
                    continue

        routing_tables[node] = table

    return routing_tables
