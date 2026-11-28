"""CIVICSHIELD interactive Nairobi urban resilience command centre."""
from __future__ import annotations
import json
import plotly.express as px
import streamlit as st
from src.civicshield.analysis import run_analysis
from src.civicshield.hazards import STRATEGIES
from src.civicshield.visuals import city_network_figure

st.set_page_config(page_title="CIVICSHIELD | Nairobi Urban Resilience",page_icon="🛡️",layout="wide")
st.markdown("""
<style>
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:#F3F6F9!important;color:#17243A!important}
.block-container{max-width:1500px;padding-top:1.25rem}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3,[data-testid="stWidgetLabel"],
[data-testid="stMetricLabel"],[data-testid="stMetricValue"],label{color:#17243A!important}
[data-testid="stMetric"]{background:#fff!important;border:1px solid #E1E8EF;border-radius:14px;padding:13px}
.hero{padding:1.8rem 2rem;border-radius:20px;color:#fff;background:linear-gradient(115deg,#12263A,#176F73);margin-bottom:1rem}
.hero h1{color:#fff!important;font-size:2.55rem}.hero p,.hero div{color:#E1F0F0!important}
.small-note{font-size:.85rem;color:#52657A}

[data-testid="stSidebar"]{background:#fff;border-right:1px solid #dce6e9}
[data-testid="stMetric"],[data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{transition:box-shadow .18s ease,border-color .18s ease}
[data-testid="stMetric"]:hover,[data-testid="stPlotlyChart"]:hover{box-shadow:0 10px 26px rgba(18,38,58,.09);border-color:#b9d2d0}
.stButton>button,.stDownloadButton>button{min-height:2.55rem;border-radius:10px;font-weight:650;transition:all .16s ease}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-1px);box-shadow:0 7px 18px rgba(18,38,58,.13)}
[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:7px;border-bottom:1px solid #dce6e9}
[data-testid="stTabs"] button[role="tab"]{padding:.72rem .9rem;font-weight:650;color:#40566a!important}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:#176f73!important}
.section-kicker{font-size:.69rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#16877f;margin:.3rem 0 .2rem}
.section-title{font-size:1.4rem;font-weight:760;letter-spacing:-.025em;color:#17243a;margin:0}
.section-copy{color:#64748b;font-size:.9rem;margin:.2rem 0 1rem}
@media(max-width:900px){.block-container{padding-left:1rem;padding-right:1rem}.hero{padding:1.5rem}}
@media(max-width:600px){.block-container{padding-top:.8rem}.hero h1{font-size:1.85rem}.section-title{font-size:1.2rem}[data-testid="stMetric"]{padding:10px}}
button:focus-visible,input:focus-visible{outline:3px solid rgba(22,135,127,.35)!important;outline-offset:2px}
</style>
""",unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🛡️ CIVICSHIELD")
    st.caption("Urban resilience digital twin")
    intensity=st.slider("Simulated rainfall intensity",0,100,75,5,help="Synthetic scenario severity; not a live weather measurement.")
    strategy_key=st.selectbox("Intervention strategy",list(STRATEGIES),format_func=lambda key:STRATEGIES[key])
    incident_count=st.slider("Simulated incidents",5,30,18,1)
    ambulance_capacity=st.slider("Ambulances per station",1,4,2,1)
    st.caption("All facilities, road segments and incidents in this initial release are synthetic.")
    st.markdown("[GitHub repository ↗](https://github.com/trevorsixey-svg/civicshield-nairobi-urban-resilience)")

@st.cache_data(show_spinner=False)
def cached_analysis(intensity_value, count_value, capacity_value):
    return run_analysis(intensity_value,count_value,capacity_value)

with st.spinner("Building the synthetic city twin and evaluating matched response scenarios..."):
    graph,facilities,incidents,comparison,details=cached_analysis(intensity,incident_count,ambulance_capacity)

selected=details[strategy_key]
selected_row=comparison[comparison["strategy"]==strategy_key].iloc[0]
dispatch=selected["dispatch"]
st.markdown("""
<section class="hero">
<div>GEOSPATIAL COMPUTING · DISASTER SIMULATION · RESILIENCE OPTIMISATION</div>
<h1>CIVICSHIELD<br>Nairobi Urban Resilience Digital Twin</h1>
<p>Explore synthetic infrastructure disruption, essential-facility accessibility and emergency-response strategies in an interactive research environment.</p>
</section>
""",unsafe_allow_html=True)
st.warning("Research prototype only. This is a synthetic schematic network, not a verified map of Nairobi roads or facilities, a live flood forecast, or operational emergency guidance.")
metrics=st.columns(4)
metrics[0].metric("Road-network nodes",f"{graph.number_of_nodes():,}")
metrics[1].metric("Road links remaining",f"{selected['public_graph'].number_of_edges():,}")
metrics[2].metric("Simulated road closures",f"{selected_row['road_closures']:,}")
metrics[3].metric("Hospital access within 15 min",f"{selected_row['hospital_access_pct']:.1f}%")

with st.sidebar:
    st.divider()
    st.markdown("### COMMAND CENTRE NAVIGATION")
    page=st.radio("Navigate",["Digital twin","Resilience comparison","Emergency response","Infrastructure inventory","Methodology & exports"],label_visibility="collapsed")
    st.divider()
    st.caption("ACTIVE SCENARIO")
    st.markdown(f"**{STRATEGIES[strategy_key]}**")
    st.caption(f"Rainfall intensity · {intensity}%")
    st.caption(f"Simulated incidents · {incident_count}")
    st.divider()
    st.markdown("[GitHub repository ↗](https://github.com/trevorsixey-svg/civicshield-nairobi-urban-resilience)")

if page=="Digital twin":
    st.markdown(f"### Scenario: {STRATEGIES[strategy_key]}")
    st.plotly_chart(city_network_figure(graph,facilities,selected["edge_status"]),use_container_width=True)
    st.caption("Schematic coordinates are positioned within an approximate Nairobi geographic extent. Road geometry and facility locations are generated, not sourced from surveyed infrastructure.")
    a,b=st.columns(2)
    a.metric("Largest connected component",f"{selected_row['largest_component_pct']:.1f}%")
    b.metric("Critical facilities reachable within 20 min",f"{selected_row['critical_facilities_reachable_pct']:.1f}%")
elif page=="Resilience comparison":
    st.markdown("### Intervention strategy ranking")
    chart=px.bar(comparison,x="strategy_name",y="score",color="strategy_name",text=comparison["score"].map(lambda x:f"{x:.3f}"),title="Transparent weighted resilience score",template="plotly_white")
    chart.update_layout(showlegend=False,paper_bgcolor="white",plot_bgcolor="white",font_color="#17243A")
    st.plotly_chart(chart,use_container_width=True)
    columns=["rank","strategy_name","score","mean_response_min","hospital_access_pct","largest_component_pct","critical_facilities_reachable_pct","road_closures"]
    st.dataframe(comparison[columns].round(2),use_container_width=True,hide_index=True)
    st.caption("Illustrative decision weights: emergency response 45%, hospital accessibility 35%, network connectivity 20%. These are transparent demonstration preferences, not an officially validated policy.")
elif page=="Emergency response":
    st.markdown("### Discrete-event emergency dispatch")
    a,b,c=st.columns(3)
    served=dispatch[dispatch["response_min"].notna()]
    a.metric("Incidents simulated",len(dispatch))
    b.metric("Mean response time",f"{served['response_min'].mean():.1f} min" if not served.empty else "Unavailable")
    c.metric("Mean dispatch queue",f"{served['queue_min'].mean():.1f} min" if not served.empty else "Unavailable")
    if not served.empty:
        hist=px.histogram(served,x="response_min",nbins=12,title="Simulated response-time distribution",template="plotly_white")
        hist.update_layout(paper_bgcolor="white",plot_bgcolor="white",font_color="#17243A")
        st.plotly_chart(hist,use_container_width=True)
    st.dataframe(dispatch[["incident_id","arrival_min","severity","station","hospital","queue_min","response_min","status"]].round(2),use_container_width=True,hide_index=True)
    st.download_button("Download dispatch simulation CSV",dispatch.to_csv(index=False).encode(),"civicshield_dispatch.csv","text/csv")
elif page=="Infrastructure inventory":
    st.markdown("### Synthetic critical infrastructure inventory")
    st.dataframe(facilities[["facility_id","name","type","category","node_id","capacity"]],use_container_width=True,hide_index=True)
    st.caption("Facility names and locations are synthetic placeholders; they do not identify actual service providers.")
else:
    st.markdown("### Scenario assumptions and metric definitions")
    st.write("Flood severity is generated from three synthetic spatial zones and the user-selected rainfall intensity. Road links above the closure threshold are removed from the public road graph. Emergency-corridor clearance restores selected primary roads only for emergency routing.")
    st.write("Hospital accessibility is the share of road junctions with a shortest-path travel time of 15 minutes or less to at least one simulated hospital. Network connectivity is the share of nodes in the largest connected component.")
    st.write("The response model uses SimPy resources to represent limited ambulance capacity, dispatch queues, outbound travel, hospital handover and return to station.")
    st.json({"strategy":strategy_key,"rainfall_intensity_pct":intensity,"incident_count":incident_count,"ambulances_per_station":ambulance_capacity,"strategy_weights":{"response":0.45,"hospital_access":0.35,"connectivity":0.20}})
    report={"scenario":{"intensity_pct":intensity,"strategy":strategy_key,"incidents":incident_count,"ambulances_per_station":ambulance_capacity},"strategy_comparison":comparison.to_dict(orient="records"),"resilience_metrics":selected["resilience"]}
    st.download_button("Download scenario summary JSON",json.dumps(report,indent=2,default=str),"civicshield_scenario_summary.json","application/json")
st.markdown("---")
st.caption("CIVICSHIELD v1.0.0 · Synthetic research demonstrator · No paid cloud services or external map tiles required")
