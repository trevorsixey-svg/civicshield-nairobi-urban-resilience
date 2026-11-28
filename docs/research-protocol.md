# Research and evaluation protocol

## Primary research question

How do spatially targeted mitigation and emergency-corridor interventions affect network connectivity, access to essential facilities and simulated emergency response under controlled urban flood disruptions?

## Objectives

1. Generate a deterministic synthetic urban road network and facility inventory.
2. Apply spatial flood severity and road-closure rules.
3. Quantify changes in network connectivity and hospital accessibility.
4. Simulate emergency dispatch with finite ambulance resources and queueing.
5. Compare mitigation strategies under matched incident schedules.
6. Examine sensitivity to hazard intensity, incident count, fleet capacity and strategy weights.

## Experimental design

Use fixed city and incident seeds. Compare strategies at multiple intensity levels, for example 20%, 40%, 60%, 80% and 100%. Repeat with several incident seeds and report mean, standard deviation and percentile ranges. Vary ambulance capacity and strategy weights to test ranking stability.

## Metrics

- Largest connected component percentage.
- Hospital access percentage within 15 minutes.
- Critical facility reachability within 20 minutes.
- Mean, median and 90th-percentile response time.
- Mean queueing time.
- Number of unreachable incidents.
- Weighted multi-criteria score.

## Reporting

Record software versions, random seeds, scenario inputs, metric definitions and limitations. Do not describe synthetic outputs as observed Nairobi performance or claim causal real-world impact.
