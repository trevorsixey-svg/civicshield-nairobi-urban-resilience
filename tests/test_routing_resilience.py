import networkx as nx
import pandas as pd

from src.civicshield.city import build_synthetic_city
from src.civicshield.hazards import build_disrupted_graph
from src.civicshield.resilience import calculate_resilience
from src.civicshield.routing import nearest_facility_time, route_path, route_time

def test_route_exists_on_baseline_network():
    graph,facilities=build_synthetic_city()
    hospitals=facilities[facilities.type=="hospital"]
    path=route_path(graph,0,int(hospitals.iloc[0].node_id))
    assert path is not None and path[0]==0
    assert route_time(graph,0,int(hospitals.iloc[0].node_id))>0

def test_resilience_metrics_are_bounded():
    graph,facilities=build_synthetic_city()
    disrupted,_=build_disrupted_graph(graph,.8)
    metrics=calculate_resilience(disrupted,facilities)
    assert 0<=metrics["largest_component_pct"]<=100
    assert 0<=metrics["hospital_access_pct"]<=100

def test_resilience_accessibility_respects_one_way_roads():
    graph = nx.DiGraph()
    graph.add_edge(1, 2, travel_min=1.0)
    graph.add_edge(2, 3, travel_min=1.0)
    facilities = pd.DataFrame([
        {"facility_id": "H1", "name": "Hospital", "type": "hospital", "node_id": 3},
        {"facility_id": "S1", "name": "Station", "type": "emergency_station", "node_id": 1},
        {"facility_id": "C1", "name": "Critical site", "type": "critical", "node_id": 3},
    ])

    metrics = calculate_resilience(graph, facilities, hospital_threshold_min=5.0)

    assert metrics["hospital_access_pct"] == 100.0
    assert metrics["largest_component_pct"] == 100.0




def test_route_helpers_handle_disconnected_and_missing_nodes():
    graph = nx.Graph()
    graph.add_nodes_from([1, 2])

    assert route_time(graph, 1, 2) is None
    assert route_time(graph, 1, 99) is None
    assert route_path(graph, 1, 2) is None
    assert route_path(graph, 1, 99) is None


def test_nearest_facility_selects_fastest_reachable_option():
    graph = nx.Graph()
    graph.add_edge(1, 2, travel_min=7.0)
    graph.add_edge(1, 3, travel_min=3.0)
    facilities = pd.DataFrame([
        {"name": "Far Hospital", "type": "hospital", "node_id": 2},
        {"name": "Near Hospital", "type": "hospital", "node_id": 3},
        {"name": "Station", "type": "emergency_station", "node_id": 1},
    ])

    assert nearest_facility_time(graph, 1, facilities, "hospital") == (
        3.0, "Near Hospital", 3
    )
    assert nearest_facility_time(graph, 1, facilities, "shelter") == (
        None, None, None
    )


def test_nearest_facility_ignores_disconnected_facilities():
    graph = nx.Graph()
    graph.add_edge(1, 2, travel_min=4.0)
    graph.add_node(3)
    facilities = pd.DataFrame([
        {"name": "Reachable", "type": "hospital", "node_id": 2},
        {"name": "Disconnected", "type": "hospital", "node_id": 3},
    ])

    assert nearest_facility_time(graph, 1, facilities, "hospital") == (
        4.0, "Reachable", 2
    )
