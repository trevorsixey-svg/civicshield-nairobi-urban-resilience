# Streamlit Community Cloud deployment

1. Push the repository to GitHub.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Create an app using this repository, branch `main`, and main file `dashboard.py`.
4. Use Python 3.11 or newer.
5. Deploy without secrets.

The public app uses a small deterministic synthetic graph and lightweight Python dependencies. It does not require external map tiles, an API key, a database or cloud infrastructure. Initial startup runs three bounded SimPy scenario comparisons and may take a short time.

The hosted application is a research demonstration. Keep large-scale experiments and any future real geospatial processing in a separate local or appropriately provisioned environment.
