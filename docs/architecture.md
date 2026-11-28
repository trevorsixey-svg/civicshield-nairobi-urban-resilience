# CIVICSHIELD system architecture

## Components

- **Synthetic city generator:** creates a deterministic 160-node road graph in an approximate Nairobi coordinate extent and assigns synthetic hospitals, emergency stations and critical facilities.
- **Hazard engine:** scores road links against synthetic flood zones and applies closure/slowdown rules.
- **Routing engine:** calculates minimum travel-time paths and essential-facility accessibility using NetworkX.
- **Emergency response engine:** uses SimPy resources to model ambulance capacity, dispatch queueing, travel, hospital handover and return.
- **Strategy evaluator:** compares no intervention, targeted drainage and emergency-corridor clearance under the same incident schedule.
- **Streamlit command centre:** displays the network, scenario metrics, strategy comparison, incident response and downloadable outputs.

## Data flow

```text
city graph + facilities + incident schedule
                    |
                    v
             hazard intensity
                    |
          +---------+---------+
          |                   |
          v                   v
     public road graph   emergency road graph
          |                   |
          v                   v
 accessibility metrics   SimPy dispatch
          |                   |
          +---------+---------+
                    |
                    v
          strategy score and ranking
                    |
                    v
             Streamlit UI
```

## Computational profile

The default graph contains 160 nodes and a few hundred links. The dashboard runs three strategy simulations over a bounded incident set. It is designed for low-memory hosting and does not require a GPU, database server, external map tiles or paid cloud infrastructure.
