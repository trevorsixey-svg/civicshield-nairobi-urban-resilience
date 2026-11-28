"""Shortest-path and facility accessibility calculations."""
from __future__ import annotations
import networkx as nx
import pandas as pd

def route_time(graph: nx.Graph, origin: int, destination: int) -> float | None:
    """Return shortest travel time in minutes, or None if disconnected."""
    if origin not in graph or destination not in graph:
        return None
    try:
        return float(nx.shortest_path_length(graph, origin, destination, weight="travel_min"))
    except nx.NetworkXNoPath:
        return None

def route_path(graph: nx.Graph, origin: int, destination: int) -> list[int] | None:
    """Return the minimum-travel-time route."""
    try:
        return nx.shortest_path(graph, origin, destination, weight="travel_min")
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None

def nearest_facility_time(graph: nx.Graph, origin: int, facilities: pd.DataFrame,
                          facility_type: str) -> tuple[float | None, str | None, int | None]:
    candidates = facilities[facilities["type"] == facility_type]
    options = []
    for row in candidates.itertuples():
        value = route_time(graph, origin, int(row.node_id))
        if value is not None:
            options.append((value, row.name, int(row.node_id)))
    return min(options, default=(None, None, None), key=lambda x: x[0] if x[0] is not None else float("inf"))
