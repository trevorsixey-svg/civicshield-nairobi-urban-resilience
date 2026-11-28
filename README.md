# CIVICSHIELD — Nairobi Urban Resilience Digital Twin

An interactive, research-oriented urban resilience demonstrator. CIVICSHIELD models a small synthetic Nairobi-inspired road network, introduces configurable disruptions, evaluates critical-facility accessibility, and compares baseline routing with a simple resilience-aware response strategy.

> **Research prototype, not an operational emergency system.** The initial network, facilities, flood zones and incident data are synthetic and geographically illustrative. They are not a verified representation of Nairobi infrastructure. Do not use the outputs for real emergency dispatch, evacuation or public-safety decisions.

## What it demonstrates

- Reproducible geospatial network generation with a fixed seed.
- Road-network modelling with NetworkX and edge-level disruption.
- Scenario-based flood and road-closure simulation.
- Shortest-path accessibility analysis for hospitals and response stations.
- Multi-criteria response prioritisation using travel time, facility criticality and network connectivity.
- Before/after scenario comparison and resilience indicators.
- Interactive Streamlit command-centre dashboard with map, metrics and downloadable scenario results.
- Automated tests, CI, research documentation and sensitivity-analysis foundations.

## Research question

How can graph-based digital-twin simulation and multi-criteria optimisation support the assessment of critical-facility accessibility and urban network resilience under localised infrastructure disruptions?

## Architecture

```text
Synthetic Nairobi-inspired spatial network
                 |
                 v
       Road graph + facilities
                 |
                 v
       Scenario / hazard engine
      (flood depth, road closures)
                 |
                 v
       Disrupted network graph
                 |
        +--------+--------+
        |                 |
        v                 v
  Accessibility       Response strategy
  and connectivity    prioritisation
        |                 |
        +--------+--------+
                 |
                 v
       Resilience indicators
                 |
                 v
       Streamlit command centre
```

## Technology

Python 3.11+, Streamlit, NetworkX, GeoPandas, Shapely, Pandas, NumPy, Plotly, Pytest and GitHub Actions. The initial hosted demonstration uses a lightweight synthetic graph and does not require a paid mapping API or cloud service.

## Run locally

```bash
git clone https://github.com/trevorsixey-svg/civicshield-nairobi-urban-resilience.git
cd civicshield-nairobi-urban-resilience
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -q
streamlit run app.py
```

macOS / Linux:

```bash
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
streamlit run app.py
```

## Scenario workflow

1. Select a hazard scenario and severity.
2. Inspect the synthetic road network and critical facilities.
3. Apply flood exposure and/or explicit road closures.
4. Recalculate route accessibility and service coverage.
5. Compare baseline and disrupted-network indicators.
6. Export the scenario summary and affected-edge table.

## Evaluation measures

- Network connectivity retention.
- Share of critical facilities reachable from at least one response station.
- Shortest-path travel-time proxy.
- Change in hospital accessibility.
- Number of disconnected road segments.
- Scenario-to-scenario sensitivity under different hazard severities.

Travel times are modelled proxies based on synthetic edge lengths and assumed speeds. They are not live traffic estimates.

## Scientific and responsible-use limitations

CIVICSHIELD currently uses a synthetic Nairobi-inspired graph. It does not yet ingest authoritative road, elevation, flood, hospital or emergency-service datasets. Hazard exposure is a simplified scenario assumption, not a hydrological flood model. Routing is graph-based and does not account for live congestion, turn restrictions, emergency driving rules or real dispatch constraints. Results are exploratory and should not be interpreted as validated predictions.

Future extensions may incorporate appropriately licensed OpenStreetMap road data, elevation rasters, validated flood-depth data, SUMO traffic simulation and calibrated emergency-response assumptions. Every external dataset must be attributed and its licence documented.

## Repository structure

- `civicshield/data.py` — reproducible synthetic network and facility generation.
- `civicshield/scenarios.py` — disruption and hazard application.
- `civicshield/analysis.py` — accessibility and resilience metrics.
- `civicshield/optimisation.py` — response-station assignment and prioritisation.
- `app.py` — Streamlit command centre.
- `tests/` — automated validation.
- `docs/` — architecture, methodology, evaluation and limitations.

## License

MIT. See [LICENSE](LICENSE).
