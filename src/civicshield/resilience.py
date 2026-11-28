"""Network resilience and essential-facility accessibility indicators."""
from __future__ import annotations
import networkx as nx
import numpy as np
import pandas as pd
from src.civicshield.routing import nearest_facility_time, route_time

def calculate_resilience(graph: nx.Graph, facilities: pd.DataFrame,
                         hospital_threshold_min: float = 15.0) -> dict:
    """Calculate transparent structural and accessibility indicators."""
    node_count = graph.number_of_nodes()
    if node_count == 0:
        raise ValueError("graph has no nodes")
    components = list(nx.connected_components(graph))
    largest = max((len(c) for c in components), default=0)
    hospitals = facilities[facilities["type"] == "hospital"]
    stations = facilities[facilities["type"] == "emergency_station"]
    critical = facilities[facilities["type"] == "critical"]
    hospital_times = [
        nearest_facility_time(graph, int(node), facilities, "hospital")[0]
        for node in graph.nodes
    ]
    reachable = [value for value in hospital_times if value is not None]
    station_access = []
    for row in critical.itertuples():
        times = [route_time(graph, int(station.node_id), int(row.node_id))
                 for station in stations.itertuples()]
        station_access.append(min((x for x in times if x is not None), default=None))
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
