"""CIVICSHIELD interactive urban resilience command centre."""
from __future__ import annotations
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from civicshield.data import build_city,graph_edges_frame
from civicshield.scenarios import SCENARIOS,apply_scenario
from civicshield.analysis import accessibility_table,resilience_metrics
from civicshield.optimisation import prioritise_facilities

st.set_page_config(page_title="CIVICSHIELD | Nairobi Digital Twin",page_icon="🛡️",layout="wide")
st.markdown("""<style>
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:#f4f7fb!important;color:#17243a!important}
.block-container{max-width:1500px;padding-top:1.2rem}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3,[data-testid="stWidgetLabel"],[data-testid="stMetricLabel"],[data-testid="stMetricValue"]{color:#17243a!important}
[data-testid="stMetric"]{background:#fff!important;border:1px solid #e2e9f1;border-radius:14px;padding:14px}
.hero{padding:1.8rem 2rem;border-radius:20px;color:#fff;background:linear-gradient(115deg,#14243d,#245b70);margin-bottom:1rem}
.hero h1{color:#fff!important;font-size:2.6rem}.hero p,.hero div{color:#e0ebf5!important}
</style>""",unsafe_allow_html=True)

@st.cache_data
def load_city(seed=42):
    graph,facilities=build_city(seed)
    return graph,facilities

base,facilities=load_city()
scenario=st.sidebar.selectbox("Disruption scenario",list(SCENARIOS))
severity=st.sidebar.slider("Hazard severity",0.0,1.0,.70,.05)
st.sidebar.caption(SCENARIOS[scenario]["description"])
disrupted,affected=apply_scenario(base,scenario,severity)
base_access=accessibility_table(base,facilities)
access=accessibility_table(disrupted,facilities)
metrics=resilience_metrics(base,disrupted,base_access,access)
priority=prioritise_facilities(access)
st.markdown("<section class='hero'><div>URBAN DIGITAL TWIN · GEOSPATIAL SIMULATION · RESILIENCE INTELLIGENCE</div><h1>CIVICSHIELD</h1><p>Nairobi Urban Resilience & Critical Infrastructure Digital Twin</p></section>",unsafe_allow_html=True)
st.warning("Research prototype. The road network and facilities are synthetic and Nairobi-inspired, not verified real-world infrastructure. Do not use for real emergency dispatch or evacuation.")
m=st.columns(4)
m[0].metric("Road network",f"{metrics['nodes']} nodes")
m[1].metric("Open road links",f"{metrics['open_roads']:,}/{metrics['total_roads']:,}")
m[2].metric("Facility accessibility",f"{metrics['facility_access_pct']:.1f}%")
m[3].metric("Mean travel-time change",f"{metrics['mean_travel_change_pct']:+.1f}%")
tabs=st.tabs(["Digital twin map","Disruption analysis","Emergency accessibility","Resilience report"])
with tabs[0]:
    st.markdown("### Synthetic Nairobi-inspired infrastructure network")
    edges=graph_edges_frame(disrupted); fig=go.Figure()
    for _,edge in edges.iterrows():
        color="#cbd5e1" if not edge.closed else "#dc3545"
        fig.add_trace(go.Scattermapbox(lat=[edge.source_lat,edge.target_lat],lon=[edge.source_lon,edge.target_lon],
            mode="lines",line=dict(width=2,color=color),hoverinfo="text",
            text=f"{edge.source} → {edge.target} | closed={edge.closed}",showlegend=False))
    palette={"hospital":"#dc3545","response_station":"#2563eb","critical":"#d69e36","shelter":"#16877f"}
    for kind,group in facilities.groupby("type"):
        fig.add_trace(go.Scattermapbox(lat=group.lat,lon=group.lon,mode="markers+text",
            text=group["name"],textposition="top right",name=kind,
            marker=dict(size=12,color=palette[kind]),hovertemplate="%{text}<extra></extra>"))
    fig.update_layout(mapbox=dict(style="open-street-map",center=dict(lat=-1.2864,lon=36.8172),zoom=11),
        margin=dict(l=0,r=0,t=20,b=0),height=620,legend=dict(orientation="h"))
    st.plotly_chart(fig,use_container_width=True)
    st.caption("Coordinates are synthetic offsets around central Nairobi. The basemap requires network access and is provided by OpenStreetMap.")
with tabs[1]:
    left,right=st.columns(2); left.metric("Affected road links",len(affected)); right.metric("Closed road links",metrics["closed_roads"])
    if not affected.empty:
        st.dataframe(affected.sort_values("exposure",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("Download affected road links",affected.to_csv(index=False),"civicshield_affected_roads.csv","text/csv")
    else: st.info("No road links are affected at this severity.")
with tabs[2]:
    st.markdown("### Critical-facility accessibility from response stations")
    st.dataframe(priority[["facility","type","criticality","nearest_station","travel_time_min","reachable","priority_score","priority_rank"]].round(2),use_container_width=True,hide_index=True)
    bar=go.Figure(go.Bar(x=priority.facility,y=priority.travel_time_min,marker_color="#315b91"))
    bar.update_layout(template="plotly_white",title="Estimated travel-time proxy to nearest response station",
        xaxis_title="Facility",yaxis_title="Modelled minutes")
    st.plotly_chart(bar,use_container_width=True)
    st.caption("Travel times are graph-based estimates using synthetic road lengths and assumed speeds, not live traffic or emergency response predictions.")
with tabs[3]:
    st.markdown("### Resilience indicators")
    st.json({"scenario":scenario,"severity":severity,**metrics})
    comparison=pd.DataFrame([
      {"state":"Baseline","reachable_facilities":metrics["baseline_reachable_facilities"],"mean_travel_min":metrics["baseline_mean_travel_min"],"open_roads":metrics["total_roads"]},
      {"state":"Disrupted","reachable_facilities":metrics["reachable_facilities"],"mean_travel_min":metrics["scenario_mean_travel_min"],"open_roads":metrics["open_roads"]}])
    st.dataframe(comparison.round(2),use_container_width=True,hide_index=True)
    st.download_button("Download resilience report",json.dumps({"scenario":scenario,"severity":severity,"metrics":metrics},indent=2),"civicshield_resilience_report.json","application/json")
st.caption("CIVICSHIELD v1.0.0 · Synthetic research demonstrator · Human judgement required")
