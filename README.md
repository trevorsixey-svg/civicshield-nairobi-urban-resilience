# CIVICSHIELD — Nairobi Urban Resilience Digital Twin


> **Access note:** Anonymous requests currently redirect to Streamlit Community Cloud sign-in. To make this application publicly viewable, change its Sharing setting to **This app is public and searchable** in Streamlit Community Cloud.

An interactive, research-oriented urban resilience demonstrator that simulates synthetic road-network disruptions, estimates changes in access to essential facilities, models emergency dispatch with discrete-event simulation, and compares transparent mitigation strategies.

> **Scope and safety:** CIVICSHIELD is a research and educational decision-support prototype. Its initial city network, facilities, hazards and incidents are synthetic and geographically situated within an approximate Nairobi bounding area. They are not surveyed roads, verified facility locations, live flood forecasts or operational emergency guidance. Do not use this prototype for real dispatch, evacuation or public-safety decisions.

## Live public Streamlit application

**[Open the CIVICSHIELD — Nairobi Urban Resilience Digital Twin public Streamlit application](https://civicshield-nairobi-urban-resilience-egjyu9p2qdovkbzmwnj7nq.streamlit.app/)**

The public application now combines an OpenStreetMap-derived Nairobi basemap with OpenFreeMap's Liberty vector style and AWS Open Data Terrarium elevation tiles. The 3D map displays real mapped streets and building features as geographic context, while the CIVICSHIELD model roads, facilities, flood influence zones and incidents remain synthetic overlays. A 2D schematic view is retained as a fallback.

## What the system demonstrates

- An OpenStreetMap-derived Nairobi basemap with 3D building rendering, served through OpenFreeMap's public vector map tiles.
- AWS Open Data Terrarium elevation tiles provide the 3D terrain model.
- A deterministic, 160-node synthetic urban road graph situated in Nairobi's approximate geographic extent, shown separately as a dashed simulation overlay.
- Synthetic hospitals, emergency stations and critical infrastructure.
- Spatially defined rainfall/flood scenarios and road-closure modelling.
- NetworkX shortest-path routing with edge-specific travel-time costs.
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
Synthetic Nairobi network + facilities + incidents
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

Python 3.11+, Streamlit, NetworkX, SimPy, NumPy, Pandas, Plotly and MapLibre GL JS. The 3D map uses OpenFreeMap's public vector map tiles and OpenStreetMap-derived data without a Google Maps key. Map tiles are loaded in the browser; the simulation engine remains local to the app. The public tile service has no SLA, so the map is contextual visualisation only and must not be used for operational emergency dispatch or life-safety decisions.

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

## Initial demonstration

The application starts with a deterministic synthetic Nairobi-like road grid. Users can adjust simulated rainfall intensity, run alternative response strategies, inspect road closures, review hospital accessibility and compare emergency response distributions. The network and facility coordinates are synthetic and should not be interpreted as actual Nairobi infrastructure.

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
- [x] Interactive 3D basemap with OpenStreetMap context, terrain, 3D buildings, flood overlays and response-route visualisation
- [ ] Replace the synthetic simulation graph with a separately validated, cached OpenStreetMap-derived road network, preserving the distinction between mapped roads and simulated hazard assumptions
- [ ] Calibration against verified open hazard and facility datasets
- [ ] Extended sensitivity experiments and research report

## License

MIT. See [LICENSE](LICENSE).
