import numpy as np
from sklearn.linear_model import LogisticRegression

# Dummy training dataset
# Features: [num_nodes, congestion, avg_latency, avg_bandwidth]
X = np.array([
    [4, 1, 5, 80],
    [6, 2, 6, 70],
    [9, 8, 15, 20],
    [12, 9, 18, 15],
    [7, 5, 10, 40],
    [5, 0, 4, 90],
    [10, 7, 14, 25]
])

# Labels:
# 0 = Dijkstra
# 1 = Bellman-Ford
# 2 = A*
# 3 = Congestion-Aware

y = np.array([0, 0, 3, 3, 2, 0, 3])

model = LogisticRegression()
model.fit(X, y)


def predict_best_algorithm(num_nodes, congestion, avg_latency, avg_bandwidth):

    features = np.array([[num_nodes, congestion, avg_latency, avg_bandwidth]])

    prediction = model.predict(features)[0]

    mapping = {
        0: "Dijkstra",
        1: "Bellman-Ford",
        2: "A*",
        3: "Congestion-Aware Dijkstra"
    }

    return mapping[prediction]
