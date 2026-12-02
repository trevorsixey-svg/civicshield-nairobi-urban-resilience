"""Real OpenStreetMap road graph and deterministic synthetic fallback for Nairobi."""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Any

import networkx as nx
import pandas as pd

CITY_CENTRE = (-1.286389, 36.817223)  # Nairobi CBD reference
# A bounded central-Nairobi study area keeps public Overpass requests modest.
# Compact central-Nairobi operating extent (about 4.4 km north-south).
# A smaller first request reduces cold-start time and public Overpass load.
CITY_BOUNDS = {
    "north": -1.261389,
    "south": -1.311389,
    "east": 36.849723,
    "west": 36.784723,
}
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
ROAD_SPEEDS_KPH = {"primary": 40.0, "secondary": 30.0, "local": 20.0}


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Approximate local planar distance in kilometres."""
    mean_lat = math.radians((lat1 + lat2) / 2)
    dx = (lon2 - lon1) * 111.32 * math.cos(mean_lat)
    dy = (lat2 - lat1) * 110.57
    return math.hypot(dx, dy)


def _nearest_node(
    graph: nx.Graph, lat: float, lon: float, used: set[int]
) -> int:
    """Snap an illustrative facility to its nearest distinct road-network node."""
    candidates = sorted(
        graph.nodes,
        key=lambda node: _distance_km(
            lat, lon, graph.nodes[node]["lat"], graph.nodes[node]["lon"]
        ) + (1000 if node in used else 0),
    )
    node = int(candidates[0])
    used.add(node)
    return node


def _attach_illustrative_facilities(graph: nx.Graph) -> pd.DataFrame:
    """Attach explicitly simulated facility placeholders to nearby road nodes."""
    if graph.number_of_nodes() == 0:
        raise ValueError("Cannot attach facilities to an empty road network")
    used: set[int] = set()
    facilities: list[dict[str, Any]] = []
    for name, lat, lon in HOSPITALS:
        node = _nearest_node(graph, lat, lon, used)
        facilities.append({
            "facility_id": f"H{len(facilities) + 1}", "name": name,
            "type": "hospital", "category": "health", "node_id": node,
            "lat": graph.nodes[node]["lat"], "lon": graph.nodes[node]["lon"],
            "capacity": 100, "data_status": "illustrative placeholder",
        })
    for name, lat, lon in STATIONS:
        node = _nearest_node(graph, lat, lon, used)
        facilities.append({
            "facility_id": f"S{len(facilities) + 1}", "name": name,
            "type": "emergency_station", "category": "emergency", "node_id": node,
            "lat": graph.nodes[node]["lat"], "lon": graph.nodes[node]["lon"],
            "capacity": 2, "data_status": "illustrative placeholder",
        })
    for index, (name, lat, lon, category) in enumerate(CRITICAL, start=1):
        node = _nearest_node(graph, lat, lon, used)
        facilities.append({
            "facility_id": f"C{index}", "name": name, "type": "critical",
            "category": category, "node_id": node,
            "lat": graph.nodes[node]["lat"], "lon": graph.nodes[node]["lon"],
            "capacity": 1, "data_status": "illustrative placeholder",
        })
    return pd.DataFrame(facilities)


def build_synthetic_city(seed: int = 42) -> tuple[nx.Graph, pd.DataFrame]:
    """Create the original deterministic 160-node fallback network."""
    graph = nx.Graph()
    rows, cols = 10, 16
    centre_lat, centre_lon = CITY_CENTRE
    for row in range(rows):
        for col in range(cols):
            node = row * cols + col
            lat = centre_lat + (row - (rows - 1) / 2) * 0.0047
            lon = centre_lon + (col - (cols - 1) / 2) * 0.0052
            jitter = (((node * 17 + seed) % 11) - 5) * 0.000035
            graph.add_node(
                node, lat=lat + jitter, lon=lon - jitter,
                row=row, col=col, osmid=None,
            )
    for row in range(rows):
        for col in range(cols):
            node = row * cols + col
            neighbours = []
            if col + 1 < cols:
                neighbours.append(node + 1)
            if row + 1 < rows:
                neighbours.append(node + cols)
            if row + 1 < rows and col + 1 < cols and (row * 3 + col * 5) % 7 == 0:
                neighbours.append(node + cols + 1)
            if row + 1 < rows and col > 0 and (row * 5 + col * 2) % 11 == 0:
                neighbours.append(node + cols - 1)
            for other in neighbours:
                a, b = graph.nodes[node], graph.nodes[other]
                length = _distance_km(a["lat"], a["lon"], b["lat"], b["lon"])
                primary = (row % 3 == 0 and col % 2 == 0) or (
                    col % 5 == 0 and other == node + 1
                )
                road_class = (
                    "primary" if primary
                    else "secondary" if (row + col) % 3 == 0
                    else "local"
                )
                speed = ROAD_SPEEDS_KPH[road_class]
                graph.add_edge(
                    node, other, length_km=length, road_class=road_class,
                    speed_kmh=speed, base_travel_min=max(0.25, length / speed * 60),
                    geometry=None, name=None, ref=None, osmid=None,
                )
    graph.graph.update({
        "city": "Nairobi central area (synthetic fallback)",
        "network_source": "synthetic_fallback",
        "network_label": "Synthetic fallback road network",
        "seed": seed,
        "node_count": graph.number_of_nodes(),
        "edge_count": graph.number_of_edges(),
    })
    return graph, _attach_illustrative_facilities(graph)


def _road_class(highway: Any) -> str:
    """Map OSM highway tags into transparent broad road classes."""
    values = highway if isinstance(highway, (list, tuple, set)) else [highway]
    tags = {str(value).lower() for value in values if value}
    if tags.intersection({"motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link"}):
        return "primary"
    if tags.intersection({"secondary", "secondary_link", "tertiary", "tertiary_link"}):
        return "secondary"
    return "local"


def build_city_from_osmnx_graph(
    osm_graph: nx.MultiDiGraph,
) -> tuple[nx.Graph, pd.DataFrame]:
    """Convert an OSMnx directed multigraph into the app's weighted simple graph."""
    if osm_graph.number_of_nodes() == 0 or osm_graph.number_of_edges() == 0:
        raise ValueError("OpenStreetMap returned an empty road graph")

    graph = nx.DiGraph()
    for node, data in osm_graph.nodes(data=True):
        graph.add_node(
            int(node),
            lat=float(data["y"]),
            lon=float(data["x"]),
            osmid=int(node),
            street_count=int(data.get("street_count", 0) or 0),
        )

    # Preserve OSM directionality so one-way streets are not accidentally routable
    # in reverse. Collapse only parallel edges with the same directed endpoints.
    for u, v, _key, data in osm_graph.edges(keys=True, data=True):
        if u == v or u not in graph or v not in graph:
            continue
        road_class = _road_class(data.get("highway"))
        length_m = float(data.get("length", 0.0) or 0.0)
        if length_m <= 0:
            a, b = graph.nodes[int(u)], graph.nodes[int(v)]
            length_m = _distance_km(a["lat"], a["lon"], b["lat"], b["lon"]) * 1000
        speed = float(data.get("speed_kph") or ROAD_SPEEDS_KPH[road_class])
        travel_seconds = data.get("travel_time")
        travel_min = (
            float(travel_seconds) / 60
            if travel_seconds is not None
            else (length_m / 1000) / max(speed, 5.0) * 60
        )
        geometry = data.get("geometry")
        geometry_coords = None
        if geometry is not None and hasattr(geometry, "coords"):
            geometry_coords = [[float(x), float(y)] for x, y in geometry.coords]
        else:
            geometry_coords = [
                [graph.nodes[int(u)]["lon"], graph.nodes[int(u)]["lat"]],
                [graph.nodes[int(v)]["lon"], graph.nodes[int(v)]["lat"]],
            ]
        edge_data = {
            "length_km": length_m / 1000,
            "road_class": road_class,
            "speed_kmh": speed,
            "base_travel_min": max(0.01, travel_min),
            "geometry": geometry_coords,
            "name": data.get("name"),
            "ref": data.get("ref"),
            "osmid": data.get("osmid"),
            "oneway": bool(data.get("oneway", False)),
            "surface": data.get("surface"),
            "lanes": data.get("lanes"),
            "maxspeed": data.get("maxspeed"),
        }
        if graph.has_edge(int(u), int(v)):
            current = graph.edges[int(u), int(v)]
            if edge_data["base_travel_min"] >= current["base_travel_min"]:
                continue
        graph.add_edge(int(u), int(v), **edge_data)

    if graph.number_of_nodes() == 0 or graph.number_of_edges() == 0:
        raise ValueError("OpenStreetMap graph could not be converted to routable roads")
    largest_component = max(nx.weakly_connected_components(graph), key=len)
    graph = graph.subgraph(largest_component).copy()
    graph.graph.update({
        "city": "Nairobi central area, Kenya",
        "network_source": "openstreetmap",
        "network_label": "Real OpenStreetMap driving network",
        "network_type": "drive",
        "node_count": graph.number_of_nodes(),
        "edge_count": graph.number_of_edges(),
        "source_attribution": "© OpenStreetMap contributors",
    })
    return graph, _attach_illustrative_facilities(graph)


@lru_cache(maxsize=1)
def build_city(seed: int = 42) -> tuple[nx.Graph, pd.DataFrame]:
    """Load real central-Nairobi roads; use the synthetic graph only if unavailable."""
    try:
        import osmnx as ox

        ox.settings.use_cache = True
        ox.settings.log_console = False
        ox.settings.timeout = 45
        ox.settings.requests_timeout = 30
        ox.settings.overpass_rate_limit = True
        bbox = (
            CITY_BOUNDS["west"],
            CITY_BOUNDS["south"],
            CITY_BOUNDS["east"],
            CITY_BOUNDS["north"],
        )
        osm_graph = ox.graph.graph_from_bbox(
            bbox=bbox,
            network_type="drive",
            simplify=True,
            retain_all=False,
            truncate_by_edge=True,
        )
        osm_graph = ox.routing.add_edge_speeds(
            osm_graph, fallback=30.0
        )
        osm_graph = ox.routing.add_edge_travel_times(osm_graph)
        return build_city_from_osmnx_graph(osm_graph)
    except Exception as exc:
        graph, facilities = build_synthetic_city(seed)
        graph.graph["network_fallback_reason"] = f"{type(exc).__name__}: {exc}"
        return graph, facilities
