from src.civicshield.city import build_synthetic_city
from src.civicshield.hazards import build_disrupted_graph

def test_zero_intensity_does_not_close_roads():
    graph,_=build_synthetic_city()
    disrupted,status=build_disrupted_graph(graph,0.0)
    assert disrupted.number_of_edges()==graph.number_of_edges()
    assert not any(row["closed"] for row in status)

def test_flood_scenario_marks_some_roads_closed():
    graph,_=build_synthetic_city()
    disrupted,status=build_disrupted_graph(graph,1.0)
    assert any(row["closed"] for row in status)
    assert disrupted.number_of_edges()<graph.number_of_edges()

def test_emergency_corridor_restores_some_primary_links_for_responders():
    graph,_=build_synthetic_city()
    public,_=build_disrupted_graph(graph,1.0,"emergency_corridors",False)
    emergency,status=build_disrupted_graph(graph,1.0,"emergency_corridors",True)
    assert emergency.number_of_edges()>=public.number_of_edges()
    assert any(row["emergency_access"] for row in status)
