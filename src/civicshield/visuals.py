"""Plotly visualisations for the schematic city network."""
from __future__ import annotations
import pandas as pd
import plotly.graph_objects as go
import networkx as nx

FACILITY_STYLE = {
    "hospital": ("#C0392B", "diamond", "Hospital"),
    "emergency_station": ("#167D83", "square", "Emergency station"),
    "critical": ("#D18B24", "star", "Critical facility"),
}

def city_network_figure(graph: nx.Graph, facilities: pd.DataFrame,
                        edge_status: pd.DataFrame, route: list[int] | None = None) -> go.Figure:
    """Render a self-contained schematic geographic network without external map tiles."""
    closed_pairs = set()
    if not edge_status.empty:
        closed_pairs = {frozenset((int(row.u), int(row.v)))
                        for row in edge_status.itertuples() if row.closed}
    open_x, open_y, closed_x, closed_y = [], [], [], []
    for u, v in graph.edges:
        a, b = graph.nodes[u], graph.nodes[v]
        target_x, target_y = (closed_x, closed_y) if frozenset((u, v)) in closed_pairs else (open_x, open_y)
        target_x.extend([a["lon"], b["lon"], None])
        target_y.extend([a["lat"], b["lat"], None])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=open_x, y=open_y, mode="lines", name="Open roads",
                             line={"color":"#9BA9B8","width":1.5}, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=closed_x, y=closed_y, mode="lines", name="Flood-affected closures",
                             line={"color":"#D94F45","width":3}, hoverinfo="skip"))
    node_x = [graph.nodes[n]["lon"] for n in graph.nodes]
    node_y = [graph.nodes[n]["lat"] for n in graph.nodes]
    fig.add_trace(go.Scatter(x=node_x,y=node_y,mode="markers",name="Road junctions",
                             marker={"size":4,"color":"#53677D"},hoverinfo="skip"))
    for kind, (colour, symbol, label) in FACILITY_STYLE.items():
        subset=facilities[facilities["type"]==kind]
        if subset.empty:
            continue
        fig.add_trace(go.Scatter(
            x=subset["lon"],y=subset["lat"],mode="markers+text",name=label,
            text=subset["name"],textposition="top center",
            marker={"size":13,"color":colour,"symbol":symbol,"line":{"width":1,"color":"white"}},
            customdata=subset[["facility_id","node_id"]].to_numpy(),
            hovertemplate="%{text}<br>ID: %{customdata[0]}<br>Node: %{customdata[1]}<extra></extra>",
        ))
    if route:
        route_x=[graph.nodes[n]["lon"] for n in route]
        route_y=[graph.nodes[n]["lat"] for n in route]
        fig.add_trace(go.Scatter(x=route_x,y=route_y,mode="lines+markers",name="Example response route",
                                 line={"color":"#7B4AB5","width":4},marker={"size":5}))
    fig.update_layout(
        title={"text":"Nairobi schematic road network — synthetic geography",
               "x":0.01,"xanchor":"left","y":0.99,"yanchor":"top"},
        template="plotly_white",height=660,margin={"l":10,"r":10,"t":145,"b":10},
        legend={"orientation":"h","yanchor":"bottom","y":0.88,"x":0,
                "font":{"size":11},"bgcolor":"rgba(255,255,255,0.92)"},
        paper_bgcolor="white",plot_bgcolor="white",
        xaxis={"title":"Longitude (approximate reference coordinates)","scaleanchor":"y","showgrid":True,"gridcolor":"#E8EDF2"},
        yaxis={"title":"Latitude (approximate reference coordinates)","showgrid":True,"gridcolor":"#E8EDF2"},
    )
    return fig
