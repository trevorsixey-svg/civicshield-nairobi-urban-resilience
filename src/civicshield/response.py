"""Discrete-event emergency dispatch simulation using SimPy."""
from __future__ import annotations
import simpy
import numpy as np
import networkx as nx
import pandas as pd

def generate_incidents(graph: nx.Graph, count: int = 18, seed: int = 2026,
                       horizon_min: float = 90.0) -> list[dict]:
    """Create a matched deterministic incident schedule for scenario comparisons."""
    if count < 1:
        raise ValueError("count must be positive")
    rng = np.random.default_rng(seed)
    nodes = np.asarray(list(graph.nodes), dtype=int)
    arrivals = np.sort(rng.uniform(0, horizon_min, count))
    selected = rng.choice(nodes, size=count, replace=True)
    return [{"incident_id": f"INC-{i+1:03d}", "arrival_min": float(arrivals[i]),
             "node_id": int(selected[i]), "severity": str(rng.choice(["moderate","high","critical"], p=[.5,.35,.15]))}
            for i in range(count)]

def simulate_dispatch(graph: nx.Graph, facilities: pd.DataFrame, incidents: list[dict],
                      ambulances_per_station: int = 2) -> pd.DataFrame:
    """Simulate nearest-station dispatch, queueing, hospital transfer and return."""
    if ambulances_per_station < 1:
        raise ValueError("ambulances_per_station must be at least one")
    stations = facilities[facilities["type"] == "emergency_station"]
    hospitals = facilities[facilities["type"] == "hospital"]
    if stations.empty or hospitals.empty:
        raise ValueError("At least one emergency station and hospital are required")
    env = simpy.Environment()
    station_rows = list(stations.itertuples())
    hospital_rows = list(hospitals.itertuples())
    resources = {
        row.facility_id: simpy.Resource(env, capacity=ambulances_per_station)
        for row in station_rows
    }

    # Precompute shortest paths once per station/hospital instead of running
    # Dijkstra repeatedly for every incident. This is critical for city graphs
    # with several thousand mapped OSM junctions.
    station_distances = {
        row.facility_id: nx.single_source_dijkstra_path_length(
            graph, int(row.node_id), weight="travel_min"
        )
        for row in station_rows
    }
    hospital_nodes = [int(row.node_id) for row in hospital_rows]
    reverse_graph = graph.reverse(copy=False) if graph.is_directed() else graph
    station_return_distances = (
        {
            row.facility_id: nx.single_source_dijkstra_path_length(
                reverse_graph, int(row.node_id), weight="travel_min"
            )
            for row in station_rows
        }
        if graph.is_directed()
        else station_distances
    )
    hospital_distances, hospital_paths = nx.multi_source_dijkstra(
        reverse_graph, hospital_nodes, weight="travel_min"
    )
    hospitals_by_node = {int(row.node_id): row for row in hospital_rows}
    hospital_return_distances = {
        int(row.node_id): nx.single_source_dijkstra_path_length(
            graph, int(row.node_id), weight="travel_min"
        )
        for row in hospital_rows
    }
    results: list[dict] = []

    def process(incident: dict):
        yield env.timeout(max(0.0, incident["arrival_min"] - env.now))
        choices = []
        for station in station_rows:
            travel = station_distances[station.facility_id].get(incident["node_id"])
            if travel is not None:
                choices.append((float(travel), station))
        if not choices:
            results.append({**incident, "station": None, "hospital": None, "queue_min": None,
                            "response_min": None, "status": "unreachable"})
            return
        outbound, station = min(choices, key=lambda x: x[0])
        resource = resources[station.facility_id]
        with resource.request() as request:
            queue_start = env.now
            yield request
            queue = env.now - queue_start
            yield env.timeout(outbound)
            transfer = hospital_distances.get(incident["node_id"])
            hospital_path = hospital_paths.get(incident["node_id"])
            if transfer is not None and hospital_path:
                hospital = hospitals_by_node[int(hospital_path[0])]
                yield env.timeout(float(transfer) + 12.0)  # illustrative handover interval
                return_time = hospital_return_distances[int(hospital.node_id)].get(
                    int(station.node_id)
                )
                if return_time is not None:
                    yield env.timeout(float(return_time))
                status, hospital_name = "served", hospital.name
            else:
                yield env.timeout(12.0)
                return_time = station_return_distances[station.facility_id].get(
                    incident["node_id"]
                )
                if return_time is not None:
                    yield env.timeout(float(return_time))
                status, hospital_name = "hospital_unreachable", None
            results.append({**incident, "station": station.name, "hospital": hospital_name,
                            "queue_min": float(queue), "response_min": float(queue + outbound),
                            "outbound_travel_min": float(outbound), "status": status})
    for incident in incidents:
        env.process(process(incident))
    env.run()
    return pd.DataFrame(results).sort_values("incident_id").reset_index(drop=True)
