from src.civicshield.city import build_city

def test_city_graph_has_expected_synthetic_scale():
    graph,facilities=build_city()
    assert graph.number_of_nodes()==160
    assert graph.number_of_edges()>200
    assert len(facilities[facilities.type=="hospital"])==3
    assert len(facilities[facilities.type=="emergency_station"])==3
    assert len(facilities[facilities.type=="critical"])==8

def test_city_is_connected_before_hazards():
    graph,_=build_city()
    assert len(list(__import__("networkx").connected_components(graph)))==1

def test_city_generation_is_deterministic():
    g1,f1=build_city(42);g2,f2=build_city(42)
    assert list(g1.edges)==list(g2.edges)
    assert f1.equals(f2)
