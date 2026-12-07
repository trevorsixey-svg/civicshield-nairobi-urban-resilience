import networkx as nx
import pandas as pd
import pytest

from src.civicshield.routing import nearest_facility_time, route_path, route_time


def make_graph():
    graph = nx.Graph()
    graph.add_edge(1, 2, travel_min=3.0)
    graph.add_edge(2, 3, travel_min=4.0)
    graph.add_node(4)
    return graph


def test_route_time_returns_weighted_shortest_path():
    graph = make_graph()
    assert route_time(graph, 1, 3) == pytest.approx(7.0)


def test_route_time_returns_none_for_missing_or_disconnected_nodes():
    graph = make_graph()
    assert route_time(graph, 1, 99) is None
    assert route_time(graph, 1, 4) is None


def test_route_path_returns_shortest_path_and_handles_unreachable_nodes():
    graph = make_graph()
    assert route_path(graph, 1, 3) == [1, 2, 3]
    assert route_path(graph, 1, 4) is None
    assert route_path(graph, 1, 99) is None


def test_nearest_facility_chooses_fastest_reachable_facility():
    graph = make_graph()
    facilities = pd.DataFrame(
        [
            {"type": "hospital", "name": "Far Hospital", "node_id": 3},
            {"type": "hospital", "name": "Near Hospital", "node_id": 2},
            {"type": "hospital", "name": "Disconnected Hospital", "node_id": 4},
            {"type": "emergency_station", "name": "Station", "node_id": 1},
        ]
    )

    assert nearest_facility_time(graph, 1, facilities, "hospital") == (
        3.0,
        "Near Hospital",
        2,
    )


def test_nearest_facility_returns_empty_result_when_no_candidate_is_reachable():
    graph = make_graph()
    facilities = pd.DataFrame(
        [{"type": "hospital", "name": "Disconnected", "node_id": 4}]
    )
    assert nearest_facility_time(graph, 1, facilities, "hospital") == (
        None,
        None,
        None,
    )


def test_nearest_facility_returns_empty_result_for_missing_facility_type():
    graph = make_graph()
    facilities = pd.DataFrame(
        [{"type": "emergency_station", "name": "Station", "node_id": 1}]
    )
    assert nearest_facility_time(graph, 1, facilities, "hospital") == (
        None,
        None,
        None,
    )
