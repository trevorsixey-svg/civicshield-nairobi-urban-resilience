"""Matched strategy experiments and transparent multi-criteria ranking."""
from __future__ import annotations
import pandas as pd
import networkx as nx
from src.civicshield.hazards import STRATEGIES, build_disrupted_graph
from src.civicshield.resilience import calculate_resilience
from src.civicshield.response import simulate_dispatch

DEFAULT_WEIGHTS = {"response": 0.45, "hospital_access": 0.35, "connectivity": 0.20}

def evaluate_strategies(graph: nx.Graph, facilities: pd.DataFrame, incidents: list[dict],
                        intensity: float, ambulances_per_station: int = 2,
                        weights: dict | None = None,
                        strategy_keys: tuple[str, ...] | None = None) -> tuple[pd.DataFrame, dict]:
    """Compare interventions using the same incident schedule and disclosed weights."""
    selected_weights = dict(weights or DEFAULT_WEIGHTS)
    if abs(sum(selected_weights.values()) - 1.0) > 1e-8 or any(v < 0 for v in selected_weights.values()):
        raise ValueError("Strategy weights must be non-negative and sum to one")
    rows, details = [], {}
    selected_keys = strategy_keys or tuple(STRATEGIES)
    unknown_keys = set(selected_keys) - set(STRATEGIES)
    if unknown_keys:
        raise ValueError(f"Unknown strategy keys: {sorted(unknown_keys)}")
    for key in selected_keys:
        label = STRATEGIES[key]
        public_graph, edge_status = build_disrupted_graph(graph, intensity, key, False)
        emergency_graph, _ = build_disrupted_graph(graph, intensity, key, True)
        resilience = calculate_resilience(public_graph, facilities)
        dispatch = simulate_dispatch(emergency_graph, facilities, incidents, ambulances_per_station)
        served = dispatch[dispatch["response_min"].notna()]
        mean_response = float(served["response_min"].mean()) if not served.empty else 60.0
        response_score = max(0.0, 1.0 - min(mean_response, 60.0) / 60.0)
        access_score = resilience["hospital_access_pct"] / 100.0
        connectivity_score = resilience["largest_component_pct"] / 100.0
        score = (selected_weights["response"] * response_score
                 + selected_weights["hospital_access"] * access_score
                 + selected_weights["connectivity"] * connectivity_score)
        rows.append({
            "strategy": key, "strategy_name": label, "score": score,
            "mean_response_min": mean_response,
            "median_response_min": float(served["response_min"].median()) if not served.empty else None,
            "p90_response_min": float(served["response_min"].quantile(.90)) if not served.empty else None,
            "mean_queue_min": float(served["queue_min"].mean()) if not served.empty else None,
            "incidents_served": int((dispatch["status"] == "served").sum()),
            "incidents_unreachable": int((dispatch["status"] == "unreachable").sum()),
            "road_closures": int(sum(item["closed"] for item in edge_status)),
            **resilience,
        })
        details[key] = {"dispatch": dispatch, "resilience": resilience,
                        "edge_status": pd.DataFrame(edge_status),
                        "public_graph": public_graph, "emergency_graph": emergency_graph}
    comparison = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    comparison["rank"] = range(1, len(comparison) + 1)
    return comparison, details
