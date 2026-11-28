from civicshield.data import build_city
from civicshield.analysis import accessibility_table,resilience_metrics
from civicshield.scenarios import apply_scenario

def test_network_is_reproducible():
    g1,f1=build_city(); g2,f2=build_city()
    assert set(g1.nodes)==set(g2.nodes)
    assert f1.equals(f2)

def test_facilities_attach_to_existing_nodes():
    graph,facilities=build_city()
    assert set(facilities.node).issubset(graph.nodes)

def test_scenario_does_not_mutate_base_graph():
    graph,_=build_city()
    before=[d["current_time_min"] for _,_,d in graph.edges(data=True)]
    changed,_=apply_scenario(graph,"Urban flash flood",.9)
    assert before==[d["current_time_min"] for _,_,d in graph.edges(data=True)]
    assert changed is not graph

def test_accessibility_contains_all_critical_destinations():
    graph,facilities=build_city()
    access=accessibility_table(graph,facilities)
    assert len(access)==len(facilities[facilities.type.isin(["hospital","critical","shelter"])])
    assert access.reachable.all()

def test_severity_validation():
    graph,_=build_city()
    try: apply_scenario(graph,"Urban flash flood",1.5)
    except ValueError: return
    raise AssertionError("Invalid severity should be rejected")

def test_resilience_metrics_are_bounded():
    graph,facilities=build_city()
    changed,_=apply_scenario(graph,"Compound disruption",.8)
    before=accessibility_table(graph,facilities); after=accessibility_table(changed,facilities)
    metrics=resilience_metrics(graph,changed,before,after)
    assert 0<=metrics["road_connectivity_pct"]<=100
    assert 0<=metrics["facility_access_pct"]<=100
