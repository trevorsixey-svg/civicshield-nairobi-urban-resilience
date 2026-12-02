# CIVICSHIELD — Nairobi Urban Resilience Digital Twin


> **Access note:** Anonymous requests currently redirect to Streamlit Community Cloud sign-in. To make this application publicly viewable, change its Sharing setting to **This app is public and searchable** in Streamlit Community Cloud.

An interactive, research-oriented urban resilience demonstrator that simulates synthetic road-network disruptions, estimates changes in access to essential facilities, models emergency dispatch with discrete-event simulation, and compares transparent mitigation strategies.

> **Scope and safety:** The central-Nairobi driving road graph is downloaded from OpenStreetMap via OSMnx when the public data service is available. The app retains a clearly labelled synthetic fallback if that download fails. Hospitals, emergency stations, critical facilities, incidents and flood scenarios remain illustrative placeholders unless separately verified. This is a research prototype, not live traffic, a validated flood forecast or operational emergency guidance. Do not use it for real dispatch or evacuation decisions.

## Live public Streamlit application

**[Open the CIVICSHIELD — Nairobi Urban Resilience Digital Twin public Streamlit application](https://civicshield-nairobi-urban-resilience-egjyu9p2qdovkbzmwnj7nq.streamlit.app/)**

The public application combines an OpenStreetMap-derived central-Nairobi driving graph with OpenFreeMap's Liberty vector style, mapped building footprints and AWS Open Data Terrarium elevation tiles. When OSM data is available, the same mapped road geometry powers routing, disruption and emergency-response calculations and is rendered in the 3D scene. The original synthetic graph remains an offline fallback. Facilities and hazard scenarios are still illustrative.

## What the system demonstrates

- An OpenStreetMap-derived Nairobi basemap with 3D building rendering, served through OpenFreeMap's public vector map tiles.
- AWS Open Data Terrarium elevation tiles provide the 3D terrain model.
- A real central-Nairobi driving road graph downloaded through OSMnx from OpenStreetMap, with mapped road geometry, road classes, names, references and edge lengths. The study area is a bounded central-Nairobi extent, not the entire county.
- Synthetic hospitals, emergency stations and critical infrastructure.
- Spatially defined rainfall/flood scenarios and road-closure modelling.
- Direction-aware NetworkX shortest-path routing on the OSM-derived graph, preserving mapped one-way streets and using OSMnx-imputed free-flow edge speeds and travel times; these are estimates, not live traffic conditions.
- SimPy discrete-event ambulance dispatch with station capacity and queueing.
- Comparative strategies: no intervention, targeted drainage and emergency-corridor clearance.
- Multi-criteria strategy ranking with disclosed weights and component scores.
- Matched rainfall-intensity sensitivity experiments with composite resilience, hospital access, emergency response and worst-case strategy robustness analysis.
- Network connectivity, hospital accessibility, emergency response and service-availability metrics.
- Interactive Streamlit command-centre dashboard and downloadable scenario results.
- MapLibre 3D city view with adjustable camera, terrain and building visibility, independent flood/road/facility overlay controls, and a modelled station-to-incident-to-hospital route for a served synthetic dispatch.
- Interactive illustrative flood-volume extrusion with a play/pause scenario-visualisation timeline; this visual ramp is not a hydrodynamic forecast or a measured water-depth model.
- Unit tests, deterministic scenarios and GitHub Actions CI.

## Architecture

```text
OpenStreetMap Nairobi road graph + illustrative facilities + incidents
                      |
                      v
            Scenario / hazard engine
          rainfall intensity -> road impact
                      |
            +---------+----------+
            |                    |
            v                    v
     NetworkX road graph    Edge hazard status
            |                    |
            v                    v
     Routing / accessibility metrics
            |
            v
     SimPy emergency dispatch simulation
            |
            v
   Strategy evaluation and transparent ranking
            |
            v
   Streamlit digital-twin command centre
```

## Technology stack

Python 3.11+, Streamlit, OSMnx, NetworkX, SimPy, NumPy, Pandas, Plotly and MapLibre GL JS. The 3D map uses OpenFreeMap's public vector map tiles and OpenStreetMap-derived data without a Google Maps key. Map tiles are loaded in the browser; the simulation engine remains local to the app. The public tile service has no SLA, so the map is contextual visualisation only and must not be used for operational emergency dispatch or life-safety decisions.

## Run locally

```bash
git clone https://github.com/trevorsixey-svg/civicshield-nairobi-urban-resilience.git
cd civicshield-nairobi-urban-resilience
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install and run:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check .
streamlit run dashboard.py
```

## Road network and data provenance

The preferred network is the central-Nairobi OpenStreetMap driving graph retrieved by OSMnx from the Overpass API. It is bounded to a central urban study area to limit download size and public-service load. OSMnx imputes missing edge speeds and calculates free-flow travel times; these are model estimates, not live congestion. The graph is cached in-process and OSMnx HTTP responses are cached on disk where the Streamlit runtime permits persistent cache storage. If the data request fails, CIVICSHIELD automatically uses the original 160-node synthetic graph and displays a warning in the dashboard. OpenStreetMap data is © OpenStreetMap contributors and is available under the ODbL; attribution is displayed in the map.

Facility names and locations, incident positions, flood influence zones, rainfall scenarios and intervention effects remain illustrative placeholders. They must be replaced or independently verified before drawing conclusions about real service coverage or public safety.

## Research question

How do spatially targeted mitigation and emergency-corridor interventions affect network connectivity, access to essential facilities and simulated emergency response under controlled urban flood disruptions?

## Evaluation plan

Experiments use fixed random seeds and matched incident schedules across strategies. Reported outputs include network connectivity, proportion of road nodes within a travel-time threshold of a hospital, mean and percentile emergency response time, queueing delay, unserved incidents and a transparent weighted strategy score. Sensitivity analysis should vary hazard intensity, incident volume, station capacity and decision weights. Results are simulation outputs, not empirical estimates of real Nairobi conditions.

## Documentation

- [Architecture](docs/architecture.md)
- [Methodology](docs/methodology.md)
- [Data dictionary](docs/data-dictionary.md)
- [Research and evaluation protocol](docs/research-protocol.md)
- [Responsible use and limitations](docs/responsible-use.md)
- [Deployment guide](docs/deployment.md)

## Roadmap

- [x] Lightweight synthetic urban network and scenario foundation
- [x] Flood disruption and road-closure simulation
- [x] Emergency dispatch and mitigation comparison
- [x] Interactive Streamlit command centre
- [x] Automated tests and CI
- [x] Interactive 3D basemap with OpenStreetMap context, mapped road geometry, terrain, 3D buildings, flood overlays and response-route visualisation
- [x] Replace the default synthetic simulation graph with a central-Nairobi OpenStreetMap-derived, direction-aware road network; retain the synthetic graph as an explicit offline fallback
- [ ] Calibration against verified open hazard and facility datasets
- [ ] Extended sensitivity experiments and research report

## License

MIT. See [LICENSE](LICENSE).
