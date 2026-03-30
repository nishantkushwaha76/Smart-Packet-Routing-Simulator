# ai/scoring_engine.py


def calculate_performance_score(cost, congestion_level):
    """
    Multi-metric AI performance scoring.
    Combines cost, delay, throughput and reliability.

    FIX #6: All components are clamped to [0, 100] before
    weighting so the final score can never go negative.
    Previously (100 - cost) could go deeply negative
    when cost > 100, corrupting the recommendation.
    """

    delay      = cost * 5
    throughput = max(100 - congestion_level * 5, 10)
    reliability = max(0, 100 - congestion_level * 5)

    # FIX #6: clamp each term individually before combining
    cost_score  = max(0, min(100 - cost,  100))   # was: (100 - cost) * 0.3  ← could go negative
    delay_score = max(0, min(100 - delay, 100))   # was: (100 - delay) * 0.2 ← same issue

    score = (
        cost_score  * 0.3 +
        delay_score * 0.2 +
        throughput  * 0.3 +
        reliability * 0.2
    )

    return round(max(0, min(score, 100)), 2)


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

    best_algo  = max(scoring, key=scoring.get)
    best_score = scoring[best_algo]

    
    if congestion_level >= 7:
        reason = "High congestion detected. Congestion-Aware routing performs best."
    elif congestion_level <= 2:
        reason = "Low congestion. Shortest-path algorithms are most efficient."
    else:
        reason = "Balanced network conditions. Selected highest performance score."

    return best_algo, best_score, reason