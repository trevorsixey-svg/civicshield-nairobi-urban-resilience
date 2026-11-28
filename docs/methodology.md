# Methodology

The city graph is a reproducible synthetic grid around an approximate central Nairobi coordinate used only as a visual anchor. It is not a real road-network extraction. Facility locations are fictional.

Road links are graph edges weighted by haversine length and assumed free-flow speed. Flood scenarios use a simplified distance-based exposure score; compound scenarios add an arterial-road penalty; road-closure scenarios close selected synthetic arterial links. This is a stylised stress test, not a hydrological model.

For each hospital, shelter and critical facility, shortest-path travel time is calculated from available response stations. The minimum finite route is reported; disconnected destinations are marked unreachable. Priority ranking combines facility criticality and travel-time exposure using a transparent heuristic, not a learned AI model.
