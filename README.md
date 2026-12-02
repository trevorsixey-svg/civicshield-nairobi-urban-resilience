# CIVICSHIELD — Nairobi Urban Resilience Digital Twin


> **Access note:** Anonymous requests currently redirect to Streamlit Community Cloud sign-in. To make this application publicly viewable, change its Sharing setting to **This app is public and searchable** in Streamlit Community Cloud.

An interactive, research-oriented urban resilience demonstrator that simulates synthetic road-network disruptions, estimates changes in access to essential facilities, models emergency dispatch with discrete-event simulation, and compares transparent mitigation strategies.

> **Scope and safety:** CIVICSHIELD is a research and educational decision-support prototype. Its initial city network, facilities, hazards and incidents are synthetic and geographically situated within an approximate Nairobi bounding area. They are not surveyed roads, verified facility locations, live flood forecasts or operational emergency guidance. Do not use this prototype for real dispatch, evacuation or public-safety decisions.

## Streamlit app URL (sign-in currently required)

**[Open the CIVICSHIELD — Nairobi Urban Resilience Digital Twin app URL (sign-in required)](https://civicshield-nairobi-urban-resilience-egjyu9p2qdovkbzmwnj7nq.streamlit.app/)**

The public application runs the synthetic scenario engine and visualises road-network disruption, emergency-response simulations and resilience-strategy comparisons. All initial roads, facilities, hazard zones and incidents are synthetic and illustrative.

## What the system demonstrates

- A deterministic, 160-node synthetic urban road graph situated in Nairobi's approximate geographic extent.
- Synthetic hospitals, emergency stations and critical infrastructure.
- Spatially defined rainfall/flood scenarios and road-closure modelling.
- NetworkX shortest-path routing with edge-specific travel-time costs.
- SimPy discrete-event ambulance dispatch with station capacity and queueing.
- Comparative strategies: no intervention, targeted drainage and emergency-corridor clearance.
- Multi-criteria strategy ranking with disclosed weights and component scores.
- Matched rainfall-intensity sensitivity experiments with composite resilience, hospital access, emergency response and worst-case strategy robustness analysis.
- Network connectivity, hospital accessibility, emergency response and service-availability metrics.
- Interactive Streamlit command-centre dashboard and downloadable scenario results.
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

Python 3.11+, Streamlit, NetworkX, SimPy, NumPy, Pandas and Plotly. The public application is intentionally lightweight and does not require a cloud database, paid API, GPU, Docker or external map tiles.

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
- [ ] Optional OpenStreetMap-derived Nairobi network with attribution and caching
- [ ] Calibration against verified open hazard and facility datasets
- [ ] Extended sensitivity experiments and research report

## License

MIT. See [LICENSE](LICENSE).
