"""Network resilience and essential-facility accessibility indicators."""
from __future__ import annotations
import networkx as nx
import numpy as np
import pandas as pd
from src.civicshield.routing import route_time

def calculate_resilience(graph: nx.Graph, facilities: pd.DataFrame,
                         hospital_threshold_min: float = 15.0) -> dict:
    """Calculate transparent structural and accessibility indicators."""
    node_count = graph.number_of_nodes()
    if node_count == 0:
        raise ValueError("graph has no nodes")
    components = (
        list(nx.weakly_connected_components(graph))
        if graph.is_directed()
        else list(nx.connected_components(graph))
    )
    largest = max((len(c) for c in components), default=0)
    hospitals = facilities[facilities["type"] == "hospital"]
    stations = facilities[facilities["type"] == "emergency_station"]
    critical = facilities[facilities["type"] == "critical"]
    # One multi-source Dijkstra pass scales much better than running a
    # separate shortest-path search from every road node on a city-sized graph.
    hospital_nodes = [int(row.node_id) for row in hospitals.itertuples() if row.node_id in graph]
    # Reverse directed roads so distance from each junction TO a hospital is
    # computed correctly while respecting one-way street restrictions.
    hospital_search_graph = graph.reverse(copy=False) if graph.is_directed() else graph
    hospital_distance = (
        nx.multi_source_dijkstra_path_length(
            hospital_search_graph, hospital_nodes, weight="travel_min"
        )
        if hospital_nodes
        else {}
    )
    hospital_times = [hospital_distance.get(node) for node in graph.nodes]
    reachable = [value for value in hospital_times if value is not None]
    station_nodes = [
        int(station.node_id)
        for station in stations.itertuples()
        if station.node_id in graph
    ]
    station_distances = (
        nx.multi_source_dijkstra_path_length(
            graph, station_nodes, weight="travel_min"
        )
        if station_nodes
        else {}
    )
    station_access = [
        station_distances.get(int(row.node_id))
        for row in critical.itertuples()
    ]
    critical_reachable = [x for x in station_access if x is not None and x <= 20.0]
    return {
        "nodes": node_count,
        "edges_remaining": graph.number_of_edges(),
        "connected_components": len(components),
        "largest_component_pct": 100.0 * largest / node_count,
        "hospital_access_pct": 100.0 * sum(x is not None and x <= hospital_threshold_min for x in hospital_times) / node_count,
        "mean_nearest_hospital_min": float(np.mean(reachable)) if reachable else None,
        "critical_facilities_reachable_pct": 100.0 * len(critical_reachable) / max(1, len(critical)),
        "hospitals": len(hospitals),
        "emergency_stations": len(stations),
        "critical_facilities": len(critical),
    }
