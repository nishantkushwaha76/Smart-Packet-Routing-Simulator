# ai/scoring_engine.py

def calculate_performance_score(cost, congestion_level):
    """
    Multi-metric AI performance scoring.
    Combines cost, delay, throughput and reliability.
    """

    delay = cost * 5
    throughput = max(100 - congestion_level * 5, 10)
    reliability = 100 - congestion_level * 5

    score = (
        (100 - cost) * 0.3 +
        (100 - delay) * 0.2 +
        throughput * 0.3 +
        reliability * 0.2
    )

    return round(score, 2)


def recommend_algorithm(results_dict, congestion_level):
    """
    Select best algorithm based on highest AI score.
    Returns (best_algorithm, score, reason)
    """

    scoring = {}

    for algo, cost in results_dict.items():
        if cost is not None:
            scoring[algo] = calculate_performance_score(cost, congestion_level)

    if not scoring:
        return None, None, "No valid path available."

    best_algo = max(scoring, key=scoring.get)
    best_score = scoring[best_algo]

    # Reason Generation
    if congestion_level > 6:
        reason = "High congestion detected. Adaptive routing performs better."
    elif congestion_level < 3:
        reason = "Low congestion. Shortest-path algorithms are efficient."
    else:
        reason = "Balanced network conditions. Selected highest performance score."

    return best_algo, best_score, reason
