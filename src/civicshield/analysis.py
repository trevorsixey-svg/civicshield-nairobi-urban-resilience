"""Cached analysis orchestration for the Streamlit command centre."""
from __future__ import annotations
from src.civicshield.city import build_city
from src.civicshield.response import generate_incidents
from src.civicshield.strategy import evaluate_strategies

def run_analysis(intensity_pct: int = 75, incident_count: int = 18,
                 ambulances_per_station: int = 2, seed: int = 2026,
                 strategy_keys: tuple[str, ...] | None = None):
    graph, facilities = build_city()
    incidents = generate_incidents(graph, incident_count, seed)
    comparison, details = evaluate_strategies(
        graph, facilities, incidents, intensity_pct / 100.0, ambulances_per_station,
        strategy_keys=strategy_keys,
    )
    return graph, facilities, incidents, comparison, details
