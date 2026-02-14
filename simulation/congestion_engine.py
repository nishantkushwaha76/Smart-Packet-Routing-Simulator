import random

def apply_congestion(G, congestion_level):
    for u,v in G.edges():
        congestion = random.randint(0, congestion_level)
        G[u][v]["congestion"] = congestion

        effective_cost = (
            G[u][v]["latency"]
            + (1 / G[u][v]["bandwidth"]) * 50
            + congestion
        )

        G[u][v]["weight"] = round(effective_cost, 2)
