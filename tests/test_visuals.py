import pandas as pd

from src.civicshield.city import build_synthetic_city
from src.civicshield.hazards import build_disrupted_graph
from src.civicshield.visuals import city_network_3d_html, city_network_figure


def test_3d_map_contains_open_map_basemap_and_clear_attribution():
    graph, facilities = build_synthetic_city()
    _, status = build_disrupted_graph(graph, 0.75)
    html = city_network_3d_html(graph, facilities, pd.DataFrame(status), intensity_pct=75)

    assert "tiles.openfreemap.org/styles/liberty" in html
    assert "maplibre-gl@6.20.0/dist/maplibre-gl.mjs" in html
    assert '<script type="module">' in html
    assert "maplibre-gl@6.16.0/dist/maplibre-gl.js" not in html
    assert "OpenStreetMap contributors" in html
    assert "OpenMapTiles" in html
    assert "attributionControl:{compact:false}" in html
    assert "elevation-tiles-prod/terrarium" in html
    assert "Mapzen / AWS Terrain Tiles" in html
    assert "synthetic" in html.lower()
    assert "civicshield-road-network" in html
    assert "civicshield-synthetic-facilities" in html
    assert "civicshield-synthetic-flood" in html


def test_3d_map_includes_all_model_roads_and_facilities():
    graph, facilities = build_synthetic_city()
    _, status = build_disrupted_graph(graph, 0.75)
    html = city_network_3d_html(graph, facilities, pd.DataFrame(status), intensity_pct=75)

    assert html.count('"from_node"') == graph.number_of_edges()
    assert html.count('"facility_type"') == len(facilities)


def test_2d_fallback_remains_available():
    graph, facilities = build_synthetic_city()
    _, status = build_disrupted_graph(graph, 0.75)
    figure = city_network_figure(graph, facilities, pd.DataFrame(status))

    assert len(figure.data) >= 4

def test_3d_map_includes_interactive_overlay_controls():
    graph, facilities = build_synthetic_city()
    _, status = build_disrupted_graph(graph, 0.75)
    html = city_network_3d_html(graph, facilities, pd.DataFrame(status), intensity_pct=75)

    assert 'id="roads"' in html
    assert 'id="flood"' in html
    assert 'id="facilities"' in html
    assert 'id="route"' in html
    assert "civicshield-demo-route" in html


def test_3d_map_renders_supplied_model_response_route():
    graph, facilities = build_synthetic_city()
    _, status = build_disrupted_graph(graph, 0.25)
    route = [0, 1, 2, 3]
    html = city_network_3d_html(
        graph, facilities, pd.DataFrame(status), intensity_pct=25, route=route
    )

    assert '"label":"Illustrative model response route"' in html
    assert '"coordinates":[[36.' in html
    assert "#7b3fe4" in html

def test_3d_map_has_flood_depth_volume_and_timeline_controls():
    graph, facilities = build_synthetic_city()
    _, status = build_disrupted_graph(graph, 0.75)
    html = city_network_3d_html(graph, facilities, pd.DataFrame(status), intensity_pct=75)

    assert "fill-extrusion-height" in html
    assert "civicshield-flood-surface" in html
    assert 'id="flood-time"' in html
    assert 'id="flood-play"' in html
    assert "updateFloodProgress" in html
    assert "Pause progression" in html

