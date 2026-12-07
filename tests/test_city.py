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


def test_road_class_maps_osm_highway_tags():
    from src.civicshield.city import _road_class

    assert _road_class("primary") == "primary"
    assert _road_class(["secondary", "tertiary"]) == "secondary"
    assert _road_class("residential") == "local"
    assert _road_class(None) == "local"


def test_osm_conversion_preserves_direction_and_fastest_parallel_edge():
    import networkx as nx
    import pytest

    from src.civicshield.city import build_city_from_osmnx_graph

    osm = nx.MultiDiGraph()
    osm.add_node(10, x=36.817, y=-1.286)
    osm.add_node(20, x=36.818, y=-1.287)
    osm.add_edge(
        10, 20, key=0, highway="primary", length=1000,
        speed_kph=40, travel_time=120, name="Slow parallel edge",
    )
    osm.add_edge(
        10, 20, key=1, highway="primary", length=900,
        speed_kph=40, travel_time=60, name="Fast parallel edge",
    )

    graph, facilities = build_city_from_osmnx_graph(osm)

    assert graph.is_directed()
    assert graph.has_edge(10, 20)
    assert not graph.has_edge(20, 10)
    assert graph.edges[10, 20]["base_travel_min"] == pytest.approx(1.0)
    assert graph.edges[10, 20]["name"] == "Fast parallel edge"
    assert graph.graph["network_source"] == "openstreetmap"
    assert len(facilities) == 14


def test_osm_conversion_rejects_empty_and_non_routable_graphs():
    import networkx as nx
    import pytest

    from src.civicshield.city import build_city_from_osmnx_graph

    with pytest.raises(ValueError, match="empty road graph"):
        build_city_from_osmnx_graph(nx.MultiDiGraph())

    graph = nx.MultiDiGraph()
    graph.add_node(1, x=36.817, y=-1.286)
    graph.add_edge(1, 1, highway="primary", length=100, travel_time=10)
    with pytest.raises(ValueError, match="could not be converted"):
        build_city_from_osmnx_graph(graph)
