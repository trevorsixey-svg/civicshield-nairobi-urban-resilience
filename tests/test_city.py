from src.civicshield.city import build_synthetic_city


def test_synthetic_fallback_has_expected_scale():
    graph, facilities = build_synthetic_city()
    assert graph.number_of_nodes() == 160
    assert graph.number_of_edges() > 200
    assert len(facilities[facilities.type == "hospital"]) == 3
    assert len(facilities[facilities.type == "emergency_station"]) == 3
    assert len(facilities[facilities.type == "critical"]) == 8


def test_synthetic_fallback_is_connected_before_hazards():
    graph, _ = build_synthetic_city()
    assert len(list(__import__("networkx").connected_components(graph))) == 1


def test_synthetic_city_generation_is_deterministic():
    graph_a, facilities_a = build_synthetic_city(42)
    graph_b, facilities_b = build_synthetic_city(42)
    assert list(graph_a.edges) == list(graph_b.edges)
    assert facilities_a.equals(facilities_b)
