"""Discrete-event emergency dispatch simulation using SimPy."""
from __future__ import annotations
import simpy
import numpy as np
import networkx as nx
import pandas as pd
from src.civicshield.routing import route_time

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
    resources = {row.facility_id: simpy.Resource(env, capacity=ambulances_per_station)
                 for row in stations.itertuples()}
    results: list[dict] = []

    def process(incident: dict):
        yield env.timeout(max(0.0, incident["arrival_min"] - env.now))
        choices = []
        for station in stations.itertuples():
            travel = route_time(graph, int(station.node_id), incident["node_id"])
            if travel is not None:
                choices.append((travel, station))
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
            hospital_options = []
            for hospital in hospitals.itertuples():
                transfer = route_time(graph, incident["node_id"], int(hospital.node_id))
                if transfer is not None:
                    hospital_options.append((transfer, hospital))
            if hospital_options:
                transfer, hospital = min(hospital_options, key=lambda x: x[0])
                yield env.timeout(transfer + 12.0)  # illustrative handover interval
                return_time = route_time(graph, int(hospital.node_id), int(station.node_id))
                if return_time is not None:
                    yield env.timeout(return_time)
                status, hospital_name = "served", hospital.name
            else:
                yield env.timeout(12.0)
                return_time = route_time(graph, incident["node_id"], int(station.node_id))
                if return_time is not None:
                    yield env.timeout(return_time)
                status, hospital_name = "hospital_unreachable", None
            results.append({**incident, "station": station.name, "hospital": hospital_name,
                            "queue_min": float(queue), "response_min": float(queue + outbound),
                            "outbound_travel_min": float(outbound), "status": status})
    for incident in incidents:
        env.process(process(incident))
    env.run()
    return pd.DataFrame(results).sort_values("incident_id").reset_index(drop=True)
