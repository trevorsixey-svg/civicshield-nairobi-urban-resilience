"""Spatial flood-hazard scoring and road-network disruption."""
from __future__ import annotations
import math
import networkx as nx

FLOOD_ZONES = [
    {"name": "West drainage basin", "lat": -1.282, "lon": 36.798, "radius_km": 1.25},
    {"name": "Central low-lying zone", "lat": -1.293, "lon": 36.819, "radius_km": 1.10},
    {"name": "East river corridor", "lat": -1.287, "lon": 36.840, "radius_km": 1.20},
]
STRATEGIES = {
    "none": "No intervention",
    "targeted_drainage": "Targeted drainage",
    "emergency_corridors": "Emergency corridor clearance",
}

def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    mean_lat = math.radians((lat1 + lat2) / 2)
    return math.hypot((lon2-lon1)*111.32*math.cos(mean_lat), (lat2-lat1)*110.57)

def edge_hazard(graph: nx.Graph, u: int, v: int, intensity: float,
                strategy: str = "none") -> float:
    """Return 0..1 synthetic flood severity at an edge midpoint."""
    if not 0 <= intensity <= 1:
        raise ValueError("intensity must be between 0 and 1")
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {strategy}")
    a, b = graph.nodes[u], graph.nodes[v]
    lat, lon = (a["lat"]+b["lat"])/2, (a["lon"]+b["lon"])/2
    spatial = 0.0
    for zone in FLOOD_ZONES:
        distance = _distance_km(lat, lon, zone["lat"], zone["lon"])
        spatial = max(spatial, max(0.0, 1.0-distance/zone["radius_km"]))
    severity = intensity * spatial
    if strategy == "targeted_drainage":
        severity *= 0.58
    return min(1.0, severity)

def build_disrupted_graph(graph: nx.Graph, intensity: float, strategy: str = "none",
                          emergency_vehicle: bool = False) -> tuple[nx.Graph, list[dict]]:
    """Build a scenario graph and return edge-level hazard/closure metadata."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {strategy}")
    disrupted = graph.copy()
    status = []
    for u, v, data in list(graph.edges(data=True)):
        severity = edge_hazard(graph, u, v, intensity, strategy)
        closed = severity >= 0.53
        emergency_access = (
            emergency_vehicle and strategy == "emergency_corridors"
            and closed and data["road_class"] == "primary"
        )
        if emergency_access:
            closed = False
            travel = data["base_travel_min"] * 1.22
        elif closed:
            travel = float("inf")
        else:
            travel = data["base_travel_min"] * (1 + severity * 1.65)
        status.append({"u": u, "v": v, "severity": severity, "closed": closed,
                       "emergency_access": emergency_access,
                       "road_class": data["road_class"], "travel_min": travel})
        if closed:
            disrupted.remove_edge(u, v)
        else:
            disrupted.edges[u, v]["travel_min"] = travel
            disrupted.edges[u, v]["flood_severity"] = severity
            disrupted.edges[u, v]["emergency_access"] = emergency_access
    return disrupted, status
