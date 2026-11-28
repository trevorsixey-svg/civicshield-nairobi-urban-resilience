"""Synthetic Nairobi-inspired road graph and critical-facility generator."""
from __future__ import annotations
import math
import networkx as nx
import pandas as pd

ANCHOR_LAT=-1.2864
ANCHOR_LON=36.8172

def haversine_km(a: tuple[float,float],b: tuple[float,float])->float:
    lat1,lon1=map(math.radians,a); lat2,lon2=map(math.radians,b)
    dlat=lat2-lat1; dlon=lon2-lon1
    h=math.sin(dlat/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 6371.0*2*math.asin(math.sqrt(h))

def build_city(seed:int=42,rows:int=11,cols:int=13):
    """Build a deterministic synthetic grid; coordinates are illustrative, not real roads."""
    if rows<5 or cols<5: raise ValueError("rows and cols must both be at least 5")
    graph=nx.Graph(); spacing=.006
    for r in range(rows):
        for c in range(cols):
            node=f"N{r:02d}_{c:02d}"
            lat=ANCHOR_LAT+(r-(rows-1)/2)*spacing
            lon=ANCHOR_LON+(c-(cols-1)/2)*spacing
            graph.add_node(node,lat=lat,lon=lon,x=c,y=r)
    for r in range(rows):
        for c in range(cols):
            u=f"N{r:02d}_{c:02d}"
            for dr,dc in [(0,1),(1,0)]:
                rr,cc=r+dr,c+dc
                if rr<rows and cc<cols:
                    v=f"N{rr:02d}_{cc:02d}"
                    a=(graph.nodes[u]["lat"],graph.nodes[u]["lon"])
                    b=(graph.nodes[v]["lat"],graph.nodes[v]["lon"])
                    length=haversine_km(a,b); arterial=(r%3==0 or c%4==0)
                    speed=42.0 if arterial else 28.0
                    graph.add_edge(u,v,length_km=length,speed_kmh=speed,
                        base_time_min=length/speed*60,current_time_min=length/speed*60,
                        flood_exposure=0.0,closed=False,road_class="arterial" if arterial else "local")
    facility_specs=[
      ("H01","Central Medical Centre","hospital",1,2,5),
      ("H02","Eastlands General","hospital",8,10,5),
      ("H03","Westlands Medical Hub","hospital",2,10,4),
      ("S01","Central Response Station","response_station",5,5,5),
      ("S02","Eastern Response Station","response_station",8,11,4),
      ("S03","Western Response Station","response_station",2,1,4),
      ("C01","Water Treatment Facility","critical",7,4,5),
      ("C02","Power Distribution Site","critical",4,9,5),
      ("C03","Emergency Shelter North","shelter",9,6,4),
      ("C04","Emergency Shelter South","shelter",1,7,4),
      ("C05","Communications Hub","critical",5,11,4),
      ("C06","Food Distribution Centre","critical",6,2,3)]
    records=[]
    for fid,name,kind,r,c,criticality in facility_specs:
        node=f"N{r:02d}_{c:02d}"
        records.append({"facility_id":fid,"name":name,"type":kind,"node":node,
            "lat":graph.nodes[node]["lat"],"lon":graph.nodes[node]["lon"],"criticality":criticality})
    return graph,pd.DataFrame(records)

def graph_edges_frame(graph:nx.Graph)->pd.DataFrame:
    rows=[]
    for u,v,d in graph.edges(data=True):
        rows.append({"source":u,"target":v,"source_lat":graph.nodes[u]["lat"],
            "source_lon":graph.nodes[u]["lon"],"target_lat":graph.nodes[v]["lat"],
            "target_lon":graph.nodes[v]["lon"],**d})
    return pd.DataFrame(rows)
