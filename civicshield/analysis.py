"""Network accessibility and resilience indicators."""
from __future__ import annotations
import math
import networkx as nx
import pandas as pd

def _reachable_time(graph:nx.Graph,source:str,target:str):
    try:
        value=float(nx.shortest_path_length(graph,source,target,weight="current_time_min"))
        return value if math.isfinite(value) else math.inf
    except (nx.NetworkXNoPath,nx.NodeNotFound):
        return math.inf

def accessibility_table(graph:nx.Graph,facilities:pd.DataFrame):
    stations=facilities[facilities.type=="response_station"]
    targets=facilities[facilities.type.isin(["hospital","critical","shelter"])]
    rows=[]
    for _,target in targets.iterrows():
        options=[]
        for _,station in stations.iterrows():
            time=_reachable_time(graph,station.node,target.node)
            if math.isfinite(time): options.append((time,station.facility_id,station["name"]))
        if options:
            best=min(options)
            rows.append({"facility_id":target.facility_id,"facility":target["name"],"type":target.type,
                "criticality":int(target.criticality),"nearest_station_id":best[1],
                "nearest_station":best[2],"travel_time_min":best[0],"reachable":True})
        else:
            rows.append({"facility_id":target.facility_id,"facility":target["name"],"type":target.type,
                "criticality":int(target.criticality),"nearest_station_id":None,"nearest_station":None,
                "travel_time_min":math.nan,"reachable":False})
    return pd.DataFrame(rows)

def resilience_metrics(base_graph,scenario_graph,base_access,scenario_access):
    base_edges=base_graph.number_of_edges()
    open_edges=sum(not d.get("closed",False) for _,_,d in scenario_graph.edges(data=True))
    base_reachable=int(base_access.reachable.sum()); current_reachable=int(scenario_access.reachable.sum())
    base_mean=float(base_access.travel_time_min.dropna().mean())
    current_mean=float(scenario_access.travel_time_min.dropna().mean())
    return {"nodes":scenario_graph.number_of_nodes(),"total_roads":base_edges,"open_roads":int(open_edges),
        "closed_roads":int(base_edges-open_edges),"road_connectivity_pct":100*open_edges/base_edges if base_edges else 0.0,
        "critical_facilities":len(scenario_access),"reachable_facilities":current_reachable,
        "facility_access_pct":100*current_reachable/len(scenario_access) if len(scenario_access) else 0.0,
        "baseline_reachable_facilities":base_reachable,"baseline_mean_travel_min":base_mean,
        "scenario_mean_travel_min":current_mean,
        "mean_travel_change_pct":100*(current_mean/base_mean-1) if base_mean else 0.0}
