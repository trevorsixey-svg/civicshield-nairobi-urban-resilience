import networkx as nx
import pandas as pd

from src.civicshield import analysis


def test_analysis_orchestrates_city_incidents_and_strategy_evaluation(monkeypatch):
    graph = nx.Graph()
    graph.add_node(1)
    facilities = pd.DataFrame([{"name": "Test Hospital", "node_id": 1}])
    incidents = [{"incident_id": "INC-001", "node_id": 1}]
    comparison = pd.DataFrame([{"strategy": "baseline", "score": 0.75}])
    details = {"baseline": {"dispatch": pd.DataFrame()} }
    calls = {}

    monkeypatch.setattr(analysis, "build_city", lambda: (graph, facilities))
    def make_incidents(supplied_graph, count, seed):
        calls["incidents"] = (supplied_graph, count, seed)
        return incidents

    monkeypatch.setattr(analysis, "generate_incidents", make_incidents)

    def evaluate(
        supplied_graph, supplied_facilities, supplied_incidents, intensity,
        ambulances_per_station, strategy_keys=None
    ):
        calls["evaluation"] = (
            supplied_graph, supplied_facilities, supplied_incidents,
            intensity, ambulances_per_station, strategy_keys
        )
        return comparison, details

    monkeypatch.setattr(analysis, "evaluate_strategies", evaluate)

    result = analysis.run_analysis(
        intensity_pct=60,
        incident_count=5,
        ambulances_per_station=3,
        seed=17,
        strategy_keys=("baseline",),
    )

    assert result[0] is graph
    assert result[1] is facilities
    assert result[2] is incidents
    assert result[3] is comparison
    assert result[4] is details
    assert calls["incidents"] == (graph, 5, 17)
    assert calls["evaluation"] == (
        graph, facilities, incidents, 0.6, 3, ("baseline",)
    )
