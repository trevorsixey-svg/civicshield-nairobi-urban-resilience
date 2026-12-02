import networkx as nx
import pandas as pd

from src.civicshield.city import build_city_from_osmnx_graph
from src.civicshield.hazards import build_disrupted_graph
from src.civicshield.visuals import city_network_3d_html


def make_osm_graph():
    graph = nx.MultiDiGraph()
    centre_lat, centre_lon = -1.286389, 36.817223
    for node in range(1, 21):
        graph.add_node(
            node,
            y=centre_lat + node * 0.0002,
            x=centre_lon + node * 0.0002,
            street_count=2,
        )
    for node in range(1, 20):
        graph.add_edge(
            node,
            node + 1,
            key=0,
            length=120.0,
            highway="primary" if node == 1 else "residential",
            speed_kph=30.0,
            travel_time=14.4,
            name=f"Nairobi test road {node}",
            osmid=1000 + node,
        )
    return graph


def test_osmnx_graph_converts_to_real_routable_road_graph():
    graph, facilities = build_city_from_osmnx_graph(make_osm_graph())

    assert graph.graph["network_source"] == "openstreetmap"
    assert graph.is_directed()
    assert graph.has_edge(1, 2)
    assert not graph.has_edge(2, 1)  # preserve the OSM one-way direction
    assert graph.number_of_nodes() == 20
    assert graph.number_of_edges() == 19
    assert graph.edges[1, 2]["road_class"] == "primary"
    assert graph.edges[2, 3]["road_class"] == "local"
    assert abs(graph.edges[1, 2]["base_travel_min"] - 0.24) < 1e-9
    assert graph.edges[1, 2]["geometry"][0] == [
        graph.nodes[1]["lon"], graph.nodes[1]["lat"]
    ]
    assert len(facilities) == 14
    assert facilities["node_id"].isin(graph.nodes).all()
    assert set(facilities["data_status"]) == {"illustrative placeholder"}


def test_osmnx_conversion_keeps_curved_mapped_road_geometry():
    from shapely.geometry import LineString

    osm_graph = make_osm_graph()
    curved = LineString([
        (osm_graph.nodes[1]["x"], osm_graph.nodes[1]["y"]),
        (36.8177, -1.2860),
        (osm_graph.nodes[2]["x"], osm_graph.nodes[2]["y"]),
    ])
    osm_graph.edges[1, 2, 0]["geometry"] = curved

    graph, _ = build_city_from_osmnx_graph(osm_graph)

    assert graph.edges[1, 2]["geometry"][1] == [36.8177, -1.2860]

def test_real_osm_road_geometry_is_passed_into_the_3d_map():
    graph, facilities = build_city_from_osmnx_graph(make_osm_graph())
    _, edge_status = build_disrupted_graph(graph, 0.0)
    html = city_network_3d_html(
        graph, facilities, pd.DataFrame(edge_status), intensity_pct=0
    )

    assert '"source":"openstreetmap"' in html
    assert "Nairobi test road 1" in html
    assert "civicshield-road-network" in html
    assert "Real OSM road geometry" in html

