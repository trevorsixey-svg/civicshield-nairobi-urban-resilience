# Methodology

## Study design

A controlled simulation compares three intervention strategies under identical synthetic incident schedules and rainfall intensity. The fixed city seed and incident seed support repeatability.

## Road network

A 10-by-16 synthetic grid creates 160 junctions. Approximate latitude/longitude coordinates situate the schematic within a Nairobi geographic extent. They do not represent surveyed streets or actual facility positions. Road travel times are derived from local planar segment lengths and illustrative road-class speeds.

## Hazard model

Three synthetic flood zones define spatial severity. Edge severity is the selected intensity multiplied by a distance-decay term. Links above a documented threshold are closed. Targeted drainage reduces the severity score. Emergency-corridor clearance restores selected primary links for emergency routing only.

## Routing and accessibility

NetworkX shortest paths minimise edge travel time. Hospital accessibility is the percentage of junctions that can reach a simulated hospital within 15 minutes. Network connectivity is the percentage of nodes in the largest connected component.

## Emergency response

SimPy models incident arrivals, limited ambulance resources, queueing, travel to incidents, hospital transfer, a fixed illustrative handover interval and return to station. The selected nearest station is based on travel time at dispatch. The model is a simplified scenario, not a validated ambulance operations model.

## Multi-criteria strategy score

The ranking score is:

`Score = 0.45 × response + 0.35 × hospital access + 0.20 × connectivity`

The response component is `max(0, 1 - min(mean response minutes, 60)/60)`. Accessibility and connectivity percentages are scaled to 0–1. Weights are illustrative preferences and should be varied in sensitivity analysis; they are not policy recommendations.

## Limitations

The model does not incorporate hydrological calibration, actual road geometry, real traffic counts, actual hospital capacity, ambulance fleet data, live weather or validated incident distributions. The model supports method demonstration only.
