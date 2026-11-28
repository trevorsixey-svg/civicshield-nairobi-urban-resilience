"""Generate a deterministic, geographically situated synthetic Nairobi road network."""
from __future__ import annotations
import math
import networkx as nx
import pandas as pd

CITY_CENTRE = (-1.286389, 36.817223)  # approximate Nairobi CBD reference only
ROWS = 10
COLS = 16
HOSPITALS = [
    ("Simulated Central Hospital", -1.2850, 36.8170),
    ("Simulated West Hospital", -1.2780, 36.7970),
    ("Simulated East Hospital", -1.2930, 36.8420),
]
STATIONS = [
    ("West Emergency Station", -1.2790, 36.7920),
    ("Central Emergency Station", -1.2870, 36.8200),
    ("East Emergency Station", -1.2920, 36.8460),
]
CRITICAL = [
    ("Water Treatment Facility", -1.3020, 36.8080, "water"),
    ("Power Substation", -1.2740, 36.8270, "energy"),
    ("Communications Hub", -1.2810, 36.8350, "communications"),
    ("Fire and Rescue Depot", -1.2970, 36.8250, "emergency"),
    ("Public Shelter North", -1.2670, 36.8130, "shelter"),
    ("Public Shelter South", -1.3070, 36.8320, "shelter"),
    ("Food Distribution Centre", -1.2900, 36.8000, "food"),
    ("Fuel Logistics Facility", -1.2730, 36.8450, "fuel"),
]

def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Approximate local planar distance; sufficient for this schematic network."""
    mean_lat = math.radians((lat1 + lat2) / 2)
    dx = (lon2 - lon1) * 111.32 * math.cos(mean_lat)
    dy = (lat2 - lat1) * 110.57
    return math.hypot(dx, dy)

def _nearest_node(graph: nx.Graph, lat: float, lon: float, used: set[int]) -> int:
    candidates = sorted(
        graph.nodes,
        key=lambda n: _distance_km(lat, lon, graph.nodes[n]["lat"], graph.nodes[n]["lon"])
        + (1000 if n in used else 0),
    )
    node = int(candidates[0])
    used.add(node)
    return node

def build_city(seed: int = 42) -> tuple[nx.Graph, pd.DataFrame]:
    """Create a 160-node road grid and synthetic facilities within Nairobi's extent."""
    graph = nx.Graph()
    used: set[int] = set()
    centre_lat, centre_lon = CITY_CENTRE
    for row in range(ROWS):
        for col in range(COLS):
            node = row * COLS + col
            lat = centre_lat + (row - (ROWS - 1) / 2) * 0.0047
            lon = centre_lon + (col - (COLS - 1) / 2) * 0.0052
            # Deterministic micro-jitter makes the synthetic grid less geometrically perfect.
            jitter = (((node * 17 + seed) % 11) - 5) * 0.000035
            graph.add_node(node, lat=lat + jitter, lon=lon - jitter, row=row, col=col)
    for row in range(ROWS):
        for col in range(COLS):
            node = row * COLS + col
            neighbours = []
            if col + 1 < COLS:
                neighbours.append(node + 1)
            if row + 1 < ROWS:
                neighbours.append(node + COLS)
            # Sparse diagonal connectors provide alternate routes.
            if row + 1 < ROWS and col + 1 < COLS and (row * 3 + col * 5) % 7 == 0:
                neighbours.append(node + COLS + 1)
            if row + 1 < ROWS and col > 0 and (row * 5 + col * 2) % 11 == 0:
                neighbours.append(node + COLS - 1)
            for other in neighbours:
                a, b = graph.nodes[node], graph.nodes[other]
                length = _distance_km(a["lat"], a["lon"], b["lat"], b["lon"])
                primary = (row % 3 == 0 and col % 2 == 0) or (col % 5 == 0 and other == node + 1)
                road_class = "primary" if primary else "secondary" if (row + col) % 3 == 0 else "local"
                speed = {"primary": 42.0, "secondary": 30.0, "local": 21.0}[road_class]
                graph.add_edge(
                    node, other, length_km=length, road_class=road_class,
                    speed_kmh=speed, base_travel_min=max(0.25, length / speed * 60),
                )
    facilities = []
    for name, lat, lon in HOSPITALS:
        node = _nearest_node(graph, lat, lon, used)
        facilities.append({"facility_id": f"H{len(facilities)+1}", "name": name,
                           "type": "hospital", "category": "health", "node_id": node,
                           "lat": graph.nodes[node]["lat"], "lon": graph.nodes[node]["lon"],
                           "capacity": 100})
    for name, lat, lon in STATIONS:
        node = _nearest_node(graph, lat, lon, used)
        facilities.append({"facility_id": f"S{len(facilities)+1}", "name": name,
                           "type": "emergency_station", "category": "emergency", "node_id": node,
                           "lat": graph.nodes[node]["lat"], "lon": graph.nodes[node]["lon"],
                           "capacity": 2})
    for i, (name, lat, lon, category) in enumerate(CRITICAL, start=1):
        node = _nearest_node(graph, lat, lon, used)
        facilities.append({"facility_id": f"C{i}", "name": name, "type": "critical",
                           "category": category, "node_id": node,
                           "lat": graph.nodes[node]["lat"], "lon": graph.nodes[node]["lon"],
                           "capacity": 1})
    graph.graph.update({"city": "Nairobi (synthetic demonstration)", "seed": seed,
                        "node_count": graph.number_of_nodes(), "edge_count": graph.number_of_edges()})
    return graph, pd.DataFrame(facilities)
