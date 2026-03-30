import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ─────────────────────────────────────────────
# Label Map
# 0 = Dijkstra
# 1 = Bellman-Ford
# 2 = A*
# 3 = Congestion-Aware Dijkstra
# ─────────────────────────────────────────────

LABEL_MAP = {
    0: "Dijkstra",
    1: "Bellman-Ford",
    2: "A*",
    3: "Congestion-Aware Dijkstra"
}

MODEL_PATH = "ai/routing_model.pkl"

# ─────────────────────────────────────────────
# Synthetic Training Dataset (60 samples)
# Features: [num_nodes, congestion, avg_latency, avg_bandwidth]
#
# Logic used to assign labels:
#   congestion <= 2 and latency <= 6           → Dijkstra (simple, low traffic)
#   congestion >= 7 or latency >= 13           → Congestion-Aware Dijkstra
#   medium congestion (3-6), medium latency    → A*
#   negative-weight simulation or sparse graph → Bellman-Ford
# ─────────────────────────────────────────────

TRAINING_DATA = np.array([
    # [nodes, congestion, latency, bandwidth]  → label

    # --- Dijkstra: small/clean networks, low congestion ---
    [4,  0,  3,  95],   # 0
    [4,  1,  4,  90],   # 0
    [5,  0,  3,  92],   # 0
    [5,  1,  5,  88],   # 0
    [6,  0,  4,  85],   # 0
    [6,  1,  5,  80],   # 0
    [4,  2,  4,  87],   # 0
    [5,  2,  5,  82],   # 0
    [3,  0,  2,  95],   # 0
    [3,  1,  3,  91],   # 0
    [4,  0,  2,  98],   # 0
    [5,  1,  4,  84],   # 0

    # --- Bellman-Ford: sparse/large graphs, varies ---
    [10, 2,  8,  55],   # 1
    [11, 3,  9,  50],   # 1
    [12, 2,  8,  52],   # 1
    [13, 3, 10,  48],   # 1
    [14, 2,  9,  45],   # 1
    [10, 1,  7,  58],   # 1
    [11, 2,  8,  54],   # 1
    [12, 3,  9,  49],   # 1

    # --- A*: medium networks, moderate congestion ---
    [7,  3,  9,  55],   # 2
    [7,  4, 10,  50],   # 2
    [8,  3,  9,  52],   # 2
    [8,  4, 10,  48],   # 2
    [7,  5, 11,  45],   # 2
    [8,  5, 12,  42],   # 2
    [9,  4, 10,  47],   # 2
    [9,  3,  9,  50],   # 2
    [6,  4, 10,  53],   # 2
    [7,  3,  8,  57],   # 2
    [8,  4, 11,  44],   # 2
    [9,  5, 12,  40],   # 2

    # --- Congestion-Aware: high congestion, high latency ---
    [8,  7, 13,  28],   # 3
    [9,  8, 15,  22],   # 3
    [10, 8, 16,  20],   # 3
    [10, 9, 17,  16],   # 3
    [11, 9, 18,  14],   # 3
    [12, 9, 18,  13],   # 3
    [9,  7, 14,  25],   # 3
    [10, 8, 15,  18],   # 3
    [11, 7, 13,  22],   # 3
    [12, 8, 16,  17],   # 3
    [8,  9, 17,  15],   # 3
    [9, 10, 19,  10],   # 3
    [10, 7, 14,  20],   # 3
    [11, 8, 15,  15],   # 3
    [12, 9, 17,  12],   # 3
    [13, 8, 16,  14],   # 3
    [13, 9, 18,  11],   # 3
    [14, 9, 19,  10],   # 3
    [14,10, 20,   8],   # 3
    [15,10, 20,   5],   # 3
])

TRAINING_LABELS = np.array([
    # Dijkstra (12)
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    # Bellman-Ford (8)
    1, 1, 1, 1, 1, 1, 1, 1,
    # A* (12)
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    # Congestion-Aware (20)
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
])


def _train_and_save_model():
    """
    Train RandomForest on the synthetic dataset,
    evaluate accuracy, and save to disk.
    """
    X_train, X_test, y_train, y_test = train_test_split(
        TRAINING_DATA, TRAINING_LABELS,
        test_size=0.2, random_state=42, stratify=TRAINING_LABELS
    )

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=6,
        random_state=42
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"[ML Model] Trained successfully | Test Accuracy: {acc * 100:.1f}%")

    # Save
    os.makedirs("ai", exist_ok=True)
    joblib.dump({"model": model, "accuracy": acc}, MODEL_PATH)

    return model, acc


def _load_model():
    """
    Load saved model from disk, or train fresh if not found.
    Returns (model, accuracy).
    """
    if os.path.exists(MODEL_PATH):
        saved = joblib.load(MODEL_PATH)
        return saved["model"], saved["accuracy"]
    else:
        return _train_and_save_model()


# Load once at module import (not every prediction call)
_model, _model_accuracy = _load_model()


def predict_best_algorithm(num_nodes, congestion, avg_latency, avg_bandwidth):
    """
    Predict the best routing algorithm given network features.

    Parameters:
        num_nodes     (int)   : Number of nodes in the network
        congestion    (float) : Current congestion level (0–10)
        avg_latency   (float) : Average link latency (ms)
        avg_bandwidth (float) : Average link bandwidth (Mbps)

    Returns:
        tuple: (algorithm_name: str, confidence: float)
    """
    features = np.array([[num_nodes, congestion, avg_latency, avg_bandwidth]])

    prediction = _model.predict(features)[0]
    probabilities = _model.predict_proba(features)[0]
    confidence = round(float(probabilities[prediction]) * 100, 1)

    return LABEL_MAP[prediction], confidence


def get_model_accuracy():
    """
    Returns the model's test accuracy as a percentage string.
    Useful for displaying in the Streamlit dashboard.
    """
    return round(_model_accuracy * 100, 1)