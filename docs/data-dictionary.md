# Data dictionary

## Road graph nodes

| Attribute | Description |
|---|---|
| node_id | Synthetic integer junction identifier |
| lat / lon | Approximate synthetic coordinates within Nairobi's extent |
| row / col | Grid position used to generate the schematic network |

## Road graph edges

| Attribute | Description |
|---|---|
| length_km | Approximate local planar segment length |
| road_class | Synthetic primary, secondary or local classification |
| speed_kmh | Illustrative road-class speed |
| base_travel_min | Free-flow travel-time assumption |
| travel_min | Scenario-adjusted edge travel time |
| flood_severity | Synthetic spatial hazard score, 0–1 |

## Facilities

facility_id, name, type, category, node_id, lat, lon and illustrative capacity. All facilities are synthetic placeholders.

## Incidents

incident_id, arrival_min, node_id and synthetic severity class. Incident schedules are generated using a fixed random seed.

## Outputs

- Network connectivity and remaining road links.
- Hospital access within the selected travel-time threshold.
- Critical-facility reachability.
- Emergency response, queue and service status.
- Strategy score and ranking.
