"""Plotly and MapLibre visualisations for the CIVICSHIELD urban twin."""
from __future__ import annotations

import json
import math

import networkx as nx
import pandas as pd
import plotly.graph_objects as go

from src.civicshield.hazards import FLOOD_ZONES

FACILITY_STYLE = {
    "hospital": ("#C0392B", "diamond", "Hospital"),
    "emergency_station": ("#167D83", "square", "Emergency station"),
    "critical": ("#D18B24", "star", "Critical facility"),
}


def city_network_figure(
    graph: nx.Graph,
    facilities: pd.DataFrame,
    edge_status: pd.DataFrame,
    route: list[int] | None = None,
) -> go.Figure:
    """Render the legacy 2D schematic network as a fallback view."""
    closed_pairs = set()
    if not edge_status.empty:
        closed_pairs = {
            frozenset((int(row.u), int(row.v)))
            for row in edge_status.itertuples()
            if row.closed
        }
    open_x, open_y, closed_x, closed_y = [], [], [], []
    for u, v in graph.edges:
        a, b = graph.nodes[u], graph.nodes[v]
        target_x, target_y = (
            (closed_x, closed_y)
            if frozenset((u, v)) in closed_pairs
            else (open_x, open_y)
        )
        geometry = graph.edges[u, v].get("geometry")
        if geometry and len(geometry) >= 2:
            path_coordinates = geometry
        else:
            path_coordinates = [
                [float(a["lon"]), float(a["lat"])],
                [float(b["lon"]), float(b["lat"])],
            ]
        target_x.extend([point[0] for point in path_coordinates] + [None])
        target_y.extend([point[1] for point in path_coordinates] + [None])
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=open_x,
            y=open_y,
            mode="lines",
            name="Open roads",
            line={"color": "#9BA9B8", "width": 1.5},
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=closed_x,
            y=closed_y,
            mode="lines",
            name="Flood-affected closures",
            line={"color": "#D94F45", "width": 3},
            hoverinfo="skip",
        )
    )
    node_x = [graph.nodes[n]["lon"] for n in graph.nodes]
    node_y = [graph.nodes[n]["lat"] for n in graph.nodes]
    fig.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            name="Road junctions",
            marker={"size": 4, "color": "#53677D"},
            hoverinfo="skip",
        )
    )
    for kind, (colour, symbol, label) in FACILITY_STYLE.items():
        subset = facilities[facilities["type"] == kind]
        if subset.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=subset["lon"],
                y=subset["lat"],
                mode="markers+text",
                name=label,
                text=subset["name"],
                textposition="top center",
                marker={
                    "size": 13,
                    "color": colour,
                    "symbol": symbol,
                    "line": {"width": 1, "color": "white"},
                },
                customdata=subset[["facility_id", "node_id"]].to_numpy(),
                hovertemplate=(
                    "%{text}<br>ID: %{customdata[0]}<br>"
                    "Node: %{customdata[1]}<extra></extra>"
                ),
            )
        )
    if route:
        route_x = [graph.nodes[n]["lon"] for n in route]
        route_y = [graph.nodes[n]["lat"] for n in route]
        fig.add_trace(
            go.Scatter(
                x=route_x,
                y=route_y,
                mode="lines+markers",
                name="Example response route",
                line={"color": "#7B4AB5", "width": 4},
                marker={"size": 5},
            )
        )
    fig.update_layout(
        title={
            "text": (
                "Nairobi OpenStreetMap road network"
                if graph.graph.get("network_source") == "openstreetmap"
                else "Nairobi schematic road network — synthetic fallback"
            ),
            "x": 0.01,
            "xanchor": "left",
            "y": 0.99,
            "yanchor": "top",
        },
        template="plotly_white",
        height=660,
        margin={"l": 10, "r": 10, "t": 145, "b": 10},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 0.88,
            "x": 0,
            "font": {"size": 11},
            "bgcolor": "rgba(255,255,255,0.92)",
        },
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis={
            "title": "Longitude (approximate reference coordinates)",
            "scaleanchor": "y",
            "showgrid": True,
            "gridcolor": "#E8EDF2",
        },
        yaxis={
            "title": "Latitude (approximate reference coordinates)",
            "showgrid": True,
            "gridcolor": "#E8EDF2",
        },
    )
    return fig


def _flood_zone_geojson(intensity_pct: int) -> dict:
    """Create illustrative circular flood influence zones, not observed flood extents."""
    features = []
    severity = max(0.0, min(1.0, float(intensity_pct) / 100.0))
    for zone in FLOOD_ZONES:
        lat_radius = float(zone["radius_km"]) / 110.57
        lon_radius = float(zone["radius_km"]) / (
            111.32 * math.cos(math.radians(float(zone["lat"])))
        )
        ring = []
        for step in range(49):
            angle = 2 * math.pi * step / 48
            ring.append(
                [
                    float(zone["lon"]) + lon_radius * math.cos(angle),
                    float(zone["lat"]) + lat_radius * math.sin(angle),
                ]
            )
        features.append(
            {
                "type": "Feature",
                "properties": {"name": zone["name"], "severity": severity},
                "geometry": {"type": "Polygon", "coordinates": [ring]},
            }
        )
    return {"type": "FeatureCollection", "features": features}


def city_network_3d_html(
    graph: nx.Graph,
    facilities: pd.DataFrame,
    edge_status: pd.DataFrame,
    intensity_pct: int = 75,
    route: list[int] | None = None,
) -> str:
    """Build an interactive OpenStreetMap-based 3D map with synthetic scenario overlays.

    The basemap uses OpenFreeMap's Liberty vector style, with MapLibre rendering
    mapped building footprints in 3D and AWS Terrarium elevation tiles for terrain.
    Model roads, facilities, flood influence zones and optional response routes
    remain explicitly synthetic and are never presented as surveyed assets.
    """
    status_lookup = {}
    if not edge_status.empty:
        for row in edge_status.itertuples():
            status_lookup[frozenset((int(row.u), int(row.v)))] = {
                "closed": bool(row.closed),
                "severity": float(row.severity),
                "emergency_access": bool(row.emergency_access),
                "road_class": str(row.road_class),
            }

    road_features = []
    visualized_pairs = set()
    for u, v in graph.edges:
        physical_pair = frozenset((int(u), int(v)))
        if physical_pair in visualized_pairs:
            continue
        visualized_pairs.add(physical_pair)
        a, b = graph.nodes[u], graph.nodes[v]
        status = status_lookup.get(
            frozenset((int(u), int(v))),
            {
                "closed": False,
                "severity": 0.0,
                "emergency_access": False,
                "road_class": "local",
            },
        )
        geometry = graph.edges[u, v].get("geometry")
        if geometry and len(geometry) >= 2:
            road_coordinates = geometry
        else:
            road_coordinates = [
                [float(a["lon"]), float(a["lat"])],
                [float(b["lon"]), float(b["lat"])],
            ]
        edge_data = graph.edges[u, v]
        road_features.append(
            {
                "type": "Feature",
                "properties": {
                    "from_node": int(u),
                    "to_node": int(v),
                    "road_name": str(edge_data.get("name") or "Unnamed road"),
                    "road_ref": str(edge_data.get("ref") or ""),
                    "surface": str(edge_data.get("surface") or "not tagged"),
                    "length_km": float(edge_data.get("length_km", 0.0)),
                    "source": str(graph.graph.get("network_source", "synthetic_fallback")),
                    **status,
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": road_coordinates,
                },
            }
        )
    roads_geojson = {"type": "FeatureCollection", "features": road_features}

    facility_features = []
    for row in facilities.itertuples():
        facility_features.append(
            {
                "type": "Feature",
                "properties": {
                    "facility_id": str(row.facility_id),
                    "name": str(row.name),
                    "facility_type": str(row.type),
                    "category": str(row.category),
                    "node_id": int(row.node_id),
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [float(row.lon), float(row.lat)],
                },
            }
        )
    facilities_geojson = {"type": "FeatureCollection", "features": facility_features}

    route_coordinates = []
    if route:
        for index, node in enumerate(route):
            if node not in graph:
                continue
            if index == 0:
                route_coordinates.append([
                    float(graph.nodes[node]["lon"]),
                    float(graph.nodes[node]["lat"]),
                ])
                continue
            previous = route[index - 1]
            if previous not in graph or not graph.has_edge(previous, node):
                continue
            edge_geometry = graph.edges[previous, node].get("geometry")
            if edge_geometry and len(edge_geometry) >= 2:
                segment = [[float(x), float(y)] for x, y in edge_geometry]
                start = [float(graph.nodes[previous]["lon"]), float(graph.nodes[previous]["lat"])]
                end = [float(graph.nodes[node]["lon"]), float(graph.nodes[node]["lat"])]
                if math.hypot(segment[0][0] - start[0], segment[0][1] - start[1]) > math.hypot(
                    segment[-1][0] - start[0], segment[-1][1] - start[1]
                ):
                    segment.reverse()
                route_coordinates.extend(segment[1:])
            else:
                route_coordinates.append([
                    float(graph.nodes[node]["lon"]),
                    float(graph.nodes[node]["lat"]),
                ])
    route_geojson = {
        "type": "FeatureCollection",
        "features": (
            [{
                "type": "Feature",
                "properties": {"label": "Illustrative model response route"},
                "geometry": {"type": "LineString", "coordinates": route_coordinates},
            }]
            if len(route_coordinates) > 1
            else []
        ),
    }

    coordinates = [
        [float(graph.nodes[node]["lon"]), float(graph.nodes[node]["lat"])]
        for node in graph.nodes
    ]
    min_lon = min(point[0] for point in coordinates)
    max_lon = max(point[0] for point in coordinates)
    min_lat = min(point[1] for point in coordinates)
    max_lat = max(point[1] for point in coordinates)
    centre_lon = (min_lon + max_lon) / 2
    centre_lat = (min_lat + max_lat) / 2

    payloads = {
        "__ROAD_DATA__": json.dumps(roads_geojson, separators=(",", ":")),
        "__FACILITY_DATA__": json.dumps(facilities_geojson, separators=(",", ":")),
        "__ROUTE_DATA__": json.dumps(route_geojson, separators=(",", ":")),
        "__FLOOD_DATA__": json.dumps(
            _flood_zone_geojson(intensity_pct), separators=(",", ":")
        ),
        "__CENTRE_LON__": str(centre_lon),
        "__CENTRE_LAT__": str(centre_lat),
        "__MIN_LON__": str(min_lon),
        "__MIN_LAT__": str(min_lat),
        "__MAX_LON__": str(max_lon),
        "__MAX_LAT__": str(max_lat),
    }

    html = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://unpkg.com/maplibre-gl@6.20.0/dist/maplibre-gl.css" rel="stylesheet">
<style>
html,body,#map{width:100%;height:100%;margin:0;padding:0;overflow:hidden}
body{font-family:Inter,Arial,sans-serif;background:#eaf0f5}
#map{position:absolute;inset:0}
.panel{position:absolute;z-index:5;top:14px;left:14px;max-width:min(340px,calc(100% - 90px));
background:rgba(255,255,255,.96);border:1px solid #d9e4ef;border-radius:13px;
padding:10px 12px;box-shadow:0 6px 22px rgba(20,45,70,.15);color:#20364d}
.panel strong{display:block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#123b70}
.panel span{display:block;margin-top:4px;font-size:11px;line-height:1.4;color:#53657a}
.controls{position:absolute;z-index:5;right:14px;top:76px;display:flex;flex-direction:column;gap:7px}
.controls button{border:1px solid #d4e0eb;border-radius:9px;background:#fff;color:#183b60;
padding:9px 11px;font-size:12px;font-weight:700;box-shadow:0 4px 13px rgba(20,45,70,.12);cursor:pointer}
.controls button:hover{background:#edf5ff}
.control-heading{font-size:9px;font-weight:800;letter-spacing:.14em;color:#72849a;padding:5px 3px 0}
.timeline-control{background:rgba(255,255,255,.97);border:1px solid #d4e0eb;border-radius:10px;padding:9px 10px;box-shadow:0 4px 13px rgba(20,45,70,.10)}
.timeline-control label{display:flex;justify-content:space-between;gap:8px;font-size:10px;font-weight:700;color:#28445f}
.timeline-control input{width:100%;accent-color:#2878d0;margin:8px 0}
.timeline-control button{width:100%;background:#eaf3ff;color:#174b7c;border:1px solid #d4e4f6;border-radius:7px;padding:7px;font-size:10px;font-weight:800}

.controls button:focus-visible{outline:3px solid rgba(40,120,208,.35);outline-offset:2px}
.controls{max-height:calc(100% - 115px);overflow-y:auto;padding:2px}
@media(max-width:600px){.controls{max-height:calc(100% - 130px);width:142px}.controls button{white-space:normal}}
.attribution{position:absolute;z-index:5;right:8px;bottom:4px;background:rgba(255,255,255,.9);padding:3px 6px;border-radius:4px;font:9px Arial,sans-serif;color:#33465c}
.attribution a{color:#245b8f;text-decoration:none}
.legend{position:absolute;z-index:5;left:14px;bottom:30px;background:rgba(255,255,255,.96);
border:1px solid #d9e4ef;border-radius:11px;padding:9px 11px;color:#33465c;
font-size:11px;box-shadow:0 4px 14px rgba(20,45,70,.12);max-width:300px}
.legend-row{display:flex;align-items:center;gap:7px;margin:4px 0}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block;flex:0 0 9px}
.line{width:20px;height:0;border-top:3px dashed #00a8a8;display:inline-block}
.disclaimer{margin-top:6px;padding-top:6px;border-top:1px solid #e2eaf2;color:#64758a;line-height:1.35}
.maplibregl-popup-content{font:12px Inter,Arial,sans-serif;color:#26384d;border-radius:10px}
.maplibregl-ctrl-attrib{font-size:10px}
@media(max-width:600px){.panel{top:8px;left:8px;padding:8px}.controls{top:72px;right:8px}.controls button{padding:8px;font-size:11px}.legend{left:8px;bottom:30px}.attribution{font-size:8px;max-width:56%;text-align:right}}
</style>
</head>
<body>
<div id="map"></div>
<div class="panel">
  <strong>CIVICSHIELD · 3D urban twin</strong>
  <span>OpenFreeMap 3D city · OSM building footprints · AWS terrain</span>
  <span id="network-summary" style="font-size:10px;color:#53657a">Preparing Nairobi road network…</span>
  <span id="map-status" style="font-size:10px;color:#167d63">Connecting to open map tiles…</span>
</div>
<div class="controls">
  <div class="control-heading">MAP LAYERS</div>
  <button id="terrain">Terrain: ON</button>
  <button id="buildings">3D buildings: ON</button>
  <button id="roads">Road network: ON</button>
  <button id="flood">Flood zones: ON</button>
  <button id="facilities">Facilities: ON</button>
  <button id="route">Response route: ON</button>
  <div class="control-heading">SCENARIO TIMELINE</div>
  <div class="timeline-control">
    <label for="flood-time">Flood progression <span id="flood-time-value">75%</span></label>
    <input id="flood-time" type="range" min="0" max="100" value="75" step="5">
    <button id="flood-play">▶ Play progression</button>
  </div>
  <button id="reset">Reset camera</button>
</div>
<div class="attribution">
  © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a>
  · © <a href="https://openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a>
  · Terrain: <a href="https://registry.opendata.aws/terrain-tiles/" target="_blank" rel="noopener">Mapzen / AWS Open Data</a>
</div>
<div class="legend">
  <div class="legend-row"><span class="line"></span> OpenStreetMap road network</div>
  <div class="legend-row"><span class="dot" style="background:#7b3fe4"></span> Illustrative response route</div>
  <div class="legend-row"><span class="dot" style="background:#d94f45"></span> Simulated road disruption</div>
  <div class="legend-row"><span class="dot" style="background:#269dd5"></span> Simulated flood volume</div>
  <div class="legend-row"><span class="dot" style="background:#c0392b"></span> Synthetic hospital</div>
  <div class="legend-row"><span class="dot" style="background:#167d83"></span> Synthetic emergency station</div>
  <div class="legend-row"><span class="dot" style="background:#d18b24"></span> Synthetic critical facility</div>
  <div class="disclaimer">Flood influence zones, model roads and facilities are synthetic research overlays, not verified flood extents or operational infrastructure.</div>
</div>
<script type="module">
let maplibregl;
try {
  maplibregl = await import('https://unpkg.com/maplibre-gl@6.20.0/dist/maplibre-gl.mjs');
} catch (error) {
  const status = document.getElementById('map-status');
  if (status) status.textContent = 'Map engine failed to load: ' + error.message;
  throw error;
}
const roads = __ROAD_DATA__;
const facilities = __FACILITY_DATA__;
const floodZones = __FLOOD_DATA__;
const centre = [__CENTRE_LON__, __CENTRE_LAT__];
const routeData = __ROUTE_DATA__;
const bounds = [[__MIN_LON__, __MIN_LAT__],[__MAX_LON__, __MAX_LAT__]];
const styleUrl = 'https://tiles.openfreemap.org/styles/liberty';
const map = new maplibregl.Map({
  container:'map',
  style:styleUrl,
  center:centre,
  zoom:14.8,
  pitch:68,
  bearing:-24,
  maxPitch:82,
  attributionControl:{compact:false}
});
map.addControl(new maplibregl.NavigationControl({visualizePitch:true}),'top-right');
map.addControl(new maplibregl.ScaleControl({maxWidth:110,unit:'metric'}),'bottom-right');
let terrainOn = true;
let buildingsOn = true;
let buildingLayerIds = [];
function firstSymbolLayer(){
  const layer = map.getStyle().layers.find(item => item.type === 'symbol');
  return layer ? layer.id : undefined;
}
map.on('load',()=>{
  const statusEl = document.getElementById('map-status');
  if(statusEl) statusEl.textContent = 'Basemap loaded · 3D scene ready';
  const networkSummary = document.getElementById('network-summary');
  if(networkSummary){
    const sourceLabel = roads.features.length
      ? (roads.features[0].properties.source === 'openstreetmap' ? 'Real OSM road geometry' : 'Synthetic fallback geometry')
      : 'No road features';
    networkSummary.textContent = sourceLabel + ' · ' + roads.features.length.toLocaleString() + ' mapped road segments';
  }
  // Open Terrarium DEM tiles provide global elevation without a proprietary key.
  map.addSource('civicshield-terrain-dem',{
    type:'raster-dem',
    tiles:['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'],
    tileSize:256,
    maxzoom:15,
    encoding:'terrarium',
    attribution:'Terrain: Mapzen / AWS Terrain Tiles'
  });
  if(terrainOn) map.setTerrain({source:'civicshield-terrain-dem',exaggeration:1.25});

  map.addSource('civicshield-road-network',{type:'geojson',data:roads});
  map.addSource('civicshield-synthetic-facilities',{type:'geojson',data:facilities});
  map.addSource('civicshield-synthetic-flood',{type:'geojson',data:floodZones});
  map.addSource('civicshield-demo-route',{type:'geojson',data:routeData});
  const before = firstSymbolLayer();

  // Soft directional lighting improves the depth of extruded building faces.
  if (typeof map.setLight === 'function') {
    map.setLight({
      anchor:'viewport',
      color:'#ffffff',
      intensity:0.48,
      position:[1.15,215,32]
    });
  }

  // Layered 3D flood-water volumes are illustrative scenario effects, not measured depths.
  map.addLayer({
    id:'civicshield-flood-zones',type:'fill-extrusion',source:'civicshield-synthetic-flood',
    paint:{
      'fill-extrusion-color':['interpolate',['linear'],['get','severity'],0,'#9bdcf3',0.5,'#269dd5',1,'#075985'],
      'fill-extrusion-height':['+',0.4,['*',['get','severity'],3.6]],
      'fill-extrusion-base':0.05,
      'fill-extrusion-opacity':0.32
    }
  },before);
  map.addLayer({
    id:'civicshield-flood-surface',type:'fill',source:'civicshield-synthetic-flood',
    paint:{
      'fill-color':['interpolate',['linear'],['get','severity'],0,'#9bdcf3',0.5,'#269dd5',1,'#075985'],
      'fill-opacity':0.20,
      'fill-outline-color':'#087eae'
    }
  },before);

  map.addLayer({
    id:'civicshield-demo-route-glow',type:'line',source:'civicshield-demo-route',
    layout:{'line-cap':'round','line-join':'round'},
    paint:{'line-color':'#ffffff','line-width':9,'line-opacity':0.88}
  },before);
  map.addLayer({
    id:'civicshield-demo-route',type:'line',source:'civicshield-demo-route',
    layout:{'line-cap':'round','line-join':'round'},
    paint:{'line-color':'#7b3fe4','line-width':5,'line-opacity':1}
  },before);

  map.addLayer({
    id:'civicshield-model-roads-open-casing',type:'line',source:'civicshield-road-network',
    filter:['all',['==',['get','closed'],false],['==',['get','emergency_access'],false]],
    layout:{'line-cap':'round','line-join':'round'},
    paint:{
      'line-color':'#ffffff',
      'line-width':['interpolate',['linear'],['zoom'],11,1.6,15,4.2,18,7],
      'line-opacity':0.92
    }
  },before);
  map.addLayer({
    id:'civicshield-model-roads-open',type:'line',source:'civicshield-road-network',
    filter:['all',['==',['get','closed'],false],['==',['get','emergency_access'],false]],
    layout:{'line-cap':'round','line-join':'round'},
    paint:{
      'line-color':['match',['get','road_class'],'primary','#2878d0','secondary','#159c91','#6b8799'],
      'line-width':['interpolate',['linear'],['zoom'],11,0.8,15,2.4,18,4],
      'line-opacity':0.94
    }
  },before);

  map.addLayer({
    id:'civicshield-model-roads-emergency',type:'line',source:'civicshield-road-network',
    filter:['==',['get','emergency_access'],true],
    paint:{'line-color':'#8b5cf6','line-width':4,'line-opacity':0.98}
  },before);

  map.addLayer({
    id:'civicshield-model-roads-closed',type:'line',source:'civicshield-road-network',
    filter:['==',['get','closed'],true],
    paint:{'line-color':'#d94f45','line-width':4,'line-opacity':0.98,'line-dasharray':[1.2,0.8]}
  },before);

  map.addLayer({
    id:'civicshield-facility-points',type:'circle',source:'civicshield-synthetic-facilities',
    paint:{
      'circle-radius':['interpolate',['linear'],['zoom'],11,5,15,9,17,12],
      'circle-color':['match',['get','facility_type'],
        'hospital','#c0392b','emergency_station','#167d83','#d18b24'],
      'circle-stroke-color':'#ffffff','circle-stroke-width':2
    }
  },before);

  map.addLayer({
    id:'civicshield-facility-labels',type:'symbol',source:'civicshield-synthetic-facilities',
    minzoom:13,
    layout:{'text-field':['get','name'],'text-size':11,'text-offset':[0,1.2],'text-anchor':'top',
      'text-allow-overlap':false},
    paint:{'text-color':'#20364d','text-halo-color':'#ffffff','text-halo-width':1.5}
  });

  // Liberty includes OSM-derived 3D building extrusions; add a fallback only if absent.
  buildingLayerIds = map.getStyle().layers
    .filter(layer => layer.type === 'fill-extrusion')
    .map(layer => layer.id);
  if(buildingLayerIds.length===0 && map.getSource('openmaptiles')){
    const labelLayer = firstSymbolLayer();
    map.addLayer({
      id:'civicshield-osm-buildings-3d',
      type:'fill-extrusion',
      source:'openmaptiles',
      'source-layer':'building',
      minzoom:14,
      filter:['!=',['get','hide_3d'],true],
      paint:{
        'fill-extrusion-color':[
          'interpolate',['linear'],['coalesce',['get','render_height'],8],
          0,'#e8e5df',30,'#c5cdd6',100,'#8798ad'
        ],
        'fill-extrusion-height':[
          'interpolate',['linear'],['zoom'],14,0,14.6,['coalesce',['get','render_height'],['get','height'],8]
        ],
        'fill-extrusion-base':['coalesce',['get','render_min_height'],['get','min_height'],0],
        'fill-extrusion-opacity':0.92
      }
    },labelLayer);
    buildingLayerIds=['civicshield-osm-buildings-3d'];
  }
  // Make existing Liberty-style extrusions visible slightly earlier for the city-scale view.
  buildingLayerIds.forEach(id=>{
    if(map.getLayer(id)) map.setLayerZoomRange(id,14,24);
  });
  map.fitBounds(bounds,{padding:{top:95,bottom:115,left:55,right:65},maxZoom:16.0,duration:900});
});

document.getElementById('terrain').addEventListener('click',()=>{
  terrainOn = !terrainOn;
  map.setTerrain(terrainOn ? {source:'civicshield-terrain-dem',exaggeration:1.25} : null);
  document.getElementById('terrain').textContent = 'Terrain: ' + (terrainOn ? 'ON' : 'OFF');
});
document.getElementById('buildings').addEventListener('click',()=>{
  buildingsOn = !buildingsOn;
  buildingLayerIds.forEach(id=>map.setLayoutProperty(id,'visibility',buildingsOn?'visible':'none'));
  document.getElementById('buildings').textContent = 'Buildings: ' + (buildingsOn ? 'ON' : 'OFF');
});
let floodProgress = 75;
let floodTimer = null;
const floodSlider = document.getElementById('flood-time');
const floodValue = document.getElementById('flood-time-value');
const floodPlay = document.getElementById('flood-play');
function updateFloodProgress(value){
  floodProgress = Math.max(0,Math.min(100,Number(value)));
  const fraction = floodProgress / 100;
  if(map.getLayer('civicshield-flood-zones')){
    map.setPaintProperty('civicshield-flood-zones','fill-extrusion-height',0.15 + fraction * 3.85);
    map.setPaintProperty('civicshield-flood-zones','fill-extrusion-opacity',0.08 + fraction * 0.34);
    map.setPaintProperty('civicshield-flood-surface','fill-opacity',0.04 + fraction * 0.24);
  }
  floodValue.textContent = Math.round(floodProgress) + '%';
  floodSlider.value = Math.round(floodProgress);
}
floodSlider.addEventListener('input',event=>updateFloodProgress(event.target.value));
floodPlay.addEventListener('click',()=>{
  if(floodTimer){
    clearInterval(floodTimer);
    floodTimer=null;
    floodPlay.textContent='▶ Play progression';
    return;
  }
  if(floodProgress>=100) updateFloodProgress(0);
  floodPlay.textContent='Ⅱ Pause progression';
  floodTimer=setInterval(()=>{
    updateFloodProgress(floodProgress+2);
    if(floodProgress>=100){
      clearInterval(floodTimer);
      floodTimer=null;
      floodPlay.textContent='↻ Replay progression';
    }
  },180);
});
document.getElementById('reset').addEventListener('click',()=>{
  map.fitBounds(bounds,{padding:{top:95,bottom:115,left:55,right:65},maxZoom:15.2,duration:700});
  map.setPitch(68);
  map.setBearing(-24);
});
function setLayerVisibility(ids, visible){
  ids.forEach(id=>{
    if(map.getLayer(id)) map.setLayoutProperty(id,'visibility',visible?'visible':'none');
  });
}
let roadsOn=true, floodOn=true, facilitiesOn=true, routeOn=true;
document.getElementById('roads').addEventListener('click',()=>{
  roadsOn=!roadsOn;
  setLayerVisibility(['civicshield-model-roads-open-casing','civicshield-model-roads-open','civicshield-model-roads-emergency','civicshield-model-roads-closed'],roadsOn);
  document.getElementById('roads').textContent='Road network: '+(roadsOn?'ON':'OFF');
});
document.getElementById('flood').addEventListener('click',()=>{
  floodOn=!floodOn;
  setLayerVisibility(['civicshield-flood-zones','civicshield-flood-surface'],floodOn);
  document.getElementById('flood').textContent='Flood zones: '+(floodOn?'ON':'OFF');
});
document.getElementById('facilities').addEventListener('click',()=>{
  facilitiesOn=!facilitiesOn;
  setLayerVisibility(['civicshield-facility-points','civicshield-facility-labels'],facilitiesOn);
  document.getElementById('facilities').textContent='Facilities: '+(facilitiesOn?'ON':'OFF');
});
document.getElementById('route').addEventListener('click',()=>{
  routeOn=!routeOn;
  setLayerVisibility(['civicshield-demo-route-glow','civicshield-demo-route'],routeOn);
  document.getElementById('route').textContent='Response route: '+(routeOn?'ON':'OFF');
});
map.on('click','civicshield-model-roads-open',event=>{
  const properties = event.features[0].properties;
  const safe = value => String(value ?? '').replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
  new maplibregl.Popup({closeButton:true})
    .setLngLat(event.lngLat)
    .setHTML('<strong>'+safe(properties.road_name)+'</strong><br>'+
      'Class: '+safe(properties.road_class)+'<br>'+
      'Reference: '+safe(properties.road_ref || 'Not tagged')+'<br>'+
      'Surface: '+safe(properties.surface)+'<br>'+
      'Length: '+Number(properties.length_km).toFixed(2)+' km<br>'+
      'Data: '+safe(properties.source))
    .addTo(map);
});
map.on('click','civicshield-facility-points',event=>{
  const p=event.features[0].properties;
  new maplibregl.Popup({closeButton:true})
    .setLngLat(event.lngLat)
    .setHTML('<strong>'+String(p.name).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))+'</strong><br>'+
      'Type: '+String(p.facility_type)+'<br>ID: '+String(p.facility_id)+'<br>Model node: '+String(p.node_id))
    .addTo(map);
});
map.on('mouseenter','civicshield-facility-points',()=>map.getCanvas().style.cursor='pointer');
map.on('mouseenter','civicshield-model-roads-open',()=>map.getCanvas().style.cursor='pointer');
map.on('mouseleave','civicshield-model-roads-open',()=>map.getCanvas().style.cursor='');
map.on('mouseleave','civicshield-facility-points',()=>map.getCanvas().style.cursor='');
let mapErrorShown = false;
map.on('error',event=>{
  if(event.error){
    console.warn('CIVICSHIELD map resource:',event.error.message);
    if(!mapErrorShown){
      mapErrorShown = true;
      const statusEl = document.getElementById('map-status');
      if(statusEl) statusEl.textContent = 'Map resource warning · check network access or refresh';
    }
  }
});
</script>
</body>
</html>
"""
    for placeholder, value in payloads.items():
        html = html.replace(placeholder, value)
    return html
