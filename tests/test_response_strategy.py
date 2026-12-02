from src.civicshield.city import build_synthetic_city
from src.civicshield.response import generate_incidents
from src.civicshield.strategy import evaluate_strategies
from src.civicshield.response import generate_incidents,simulate_dispatch
from src.civicshield.strategy import evaluate_strategies

def test_incident_schedule_is_reproducible():
    graph,_=build_synthetic_city()
    assert generate_incidents(graph,10,12)==generate_incidents(graph,10,12)

def test_dispatch_returns_one_record_per_incident():
    graph,facilities=build_synthetic_city()
    incidents=generate_incidents(graph,8,7)
    result=simulate_dispatch(graph,facilities,incidents,2)
    assert len(result)==8
    assert set(result.status).issubset({"served","hospital_unreachable","unreachable"})

def test_strategy_comparison_contains_all_interventions():
    graph,facilities=build_synthetic_city()
    incidents=generate_incidents(graph,6,4)
    comparison,details=evaluate_strategies(graph,facilities,incidents,.7,2)
    assert len(comparison)==3
    assert set(comparison.strategy)=={"none","targeted_drainage","emergency_corridors"}
    assert set(details)==set(comparison.strategy)
    assert comparison.score.between(0,1).all()

def test_selected_strategy_evaluation_can_skip_other_scenarios():
    graph, facilities = build_synthetic_city()
    incidents = generate_incidents(graph, count=3, seed=7)
    comparison, details = evaluate_strategies(
        graph,
        facilities,
        incidents,
        intensity=0.2,
        ambulances_per_station=1,
        strategy_keys=("no_intervention",),
    )

    assert comparison["strategy"].tolist() == ["no_intervention"]
    assert list(details) == ["no_intervention"]

