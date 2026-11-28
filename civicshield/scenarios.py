"""Hazard scenarios and edge-level disruption modelling."""
from __future__ import annotations
import math
import networkx as nx
import pandas as pd

SCENARIOS={
 "Urban flash flood":{"description":"Localised intense rainfall creates water accumulation around a synthetic low-lying zone.","radius_km":1.25,"base_depth_m":.25},
 "Major road closure":{"description":"A key synthetic arterial corridor is unavailable due to an incident.","radius_km":.70,"base_depth_m":0.0},
 "Compound disruption":{"description":"Flood exposure and a major corridor closure occur together.","radius_km":1.45,"base_depth_m":.35}}

def distance_km(lat1,lon1,lat2,lon2):
    radius=6371.0; p1,p2=math.radians(lat1),math.radians(lat2)
    dp=math.radians(lat2-lat1); dl=math.radians(lon2-lon1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*radius*math.asin(math.sqrt(a))

def apply_scenario(base:nx.Graph,scenario:str,severity:float=.7,centre=None):
    """Return a modified graph and affected-edge report; never mutate baseline."""
    if scenario not in SCENARIOS: raise ValueError(f"Unknown scenario: {scenario}")
    if not 0<=severity<=1: raise ValueError("severity must be between 0 and 1")
    graph=base.copy(); centre=centre or (-1.2864,36.8172)
    radius=SCENARIOS[scenario]["radius_km"]*(.55+.9*severity); affected=[]
    for u,v,data in graph.edges(data=True):
        a=graph.nodes[u]; b=graph.nodes[v]
        mid_lat=(a["lat"]+b["lat"])/2; mid_lon=(a["lon"]+b["lon"])/2
        distance=distance_km(mid_lat,mid_lon,*centre)
        exposure=max(0.0,1.0-distance/radius)
        if scenario=="Major road closure":
            exposure=1.0 if data["road_class"]=="arterial" and abs(a["y"]-b["y"])<.1 and abs(mid_lat-centre[0])<.004 else 0.0
        elif scenario=="Compound disruption" and data["road_class"]=="arterial":
            exposure=min(1.0,exposure+.25)
        depth=exposure*SCENARIOS[scenario]["base_depth_m"]*severity/.7 if scenario!="Major road closure" else 0.0
        closed=exposure>.62 and (severity>.78 or scenario=="Major road closure")
        multiplier=1.0+exposure*severity*3.5
        if closed: multiplier=float("inf")
        data.update({"flood_exposure":round(exposure,4),"flood_depth_m":round(depth,3),
                     "closed":closed,"current_time_min":data["base_time_min"]*multiplier})
        if exposure>.05 or closed:
            affected.append({"source":u,"target":v,"exposure":round(exposure,4),"depth_m":round(depth,3),
                             "closed":closed,"road_class":data["road_class"]})
    return graph,pd.DataFrame(affected)
