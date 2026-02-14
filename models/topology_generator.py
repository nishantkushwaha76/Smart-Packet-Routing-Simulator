import networkx as nx
import random

def create_topology(choice):
    G = nx.Graph()

    if choice == "Small Network":
        edges = [("A","B",4),("A","C",2),("B","C",5),("B","D",10),("C","D",3)]
    elif choice == "Medium Network":
        edges = [("A","B",4),("A","C",2),("B","D",7),("C","D",3),
                 ("C","E",6),("D","F",4),("E","F",2),("B","E",8)]
    else:
        edges = [("A","B",4),("A","C",2),("B","D",7),("C","D",3),
                 ("C","E",6),("D","F",4),("E","F",2),("B","E",8),
                 ("F","G",5),("E","H",3),("G","H",4),
                 ("H","I",6),("G","I",2)]

    for u,v,w in edges:
        bandwidth = random.randint(10,100)
        latency = random.randint(1,20)

        G.add_edge(u,v,
                   base_weight=w,
                   congestion=0,
                   bandwidth=bandwidth,
                   latency=latency,
                   weight=w)

    return G
