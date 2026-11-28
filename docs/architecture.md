# Architecture

CIVICSHIELD uses a synthetic spatial graph. Nodes represent junctions and weighted edges represent road links with assumed lengths and speeds. Synthetic facilities attach to graph nodes. The scenario engine copies the baseline graph before applying exposure, travel-time penalties and closures. The analysis layer calculates shortest-path accessibility from response stations to critical destinations. The resilience layer compares baseline and disrupted indicators. Streamlit provides scenario controls and report export.

The first version is lightweight for Streamlit Community Cloud and local development on an 8 GB RAM computer. It requires no paid cloud database or map API.
