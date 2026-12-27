# Real-Time Inventory & Lifecycle Management

Synthetic batch-level perishable inventory with FIFO/FEFO allocation, expiration risk, forecasting and replenishment analytics.

> **Portfolio demonstration:** Inspired by an engagement context. This repository contains no confidential records, production credentials, actual client telemetry or verified performance claims. All datasets and calculated outcomes are synthetic and reproducible.

## Executive summary

The application demonstrates freshness monitoring, spoilage prevention, expiration-aware allocation and equipment maintenance. The local application is fully executable without Azure, SQL Server, paid maps or proprietary client systems. SQL Server and Azure Synapse files document a proposed enterprise target rather than a claimed deployment.

## Business problem

Manual operational records fragment accountability and delay exception discovery. This project creates a reproducible technical baseline for governed ingestion, transparent calculations and interactive decision support.

## Project objectives

- Generate deterministic synthetic operational data.
- Validate, transform and analyze records with tested Python modules.
- Present operational KPIs, exceptions and trends in a custom dark Streamlit interface.
- Export datasets and analytical summaries for review.
- Preserve a clear separation between historical context, proposed architecture and demonstration results.

## System architecture

Source generators → validation and transformation → local SQLite or in-memory analytical model → tested domain algorithms → Plotly and Streamlit dashboards → CSV, Excel and text reports. See `docs/architecture/ARCHITECTURE.md` and the SQL directory for the enterprise mapping.

## Technology stack

Python 3.11+, Streamlit, Pandas, NumPy, Plotly, SQLite, OpenPyXL and Pytest.

## Application screenshots

![Application overview](assets/screenshots/application-overview.png)


![Analytical workflow](assets/screenshots/02_analytical_workflow.png)

*Analytical workflow: representative analytical results from the application.*
The screenshot is captured from the local synthetic demonstration. Architecture illustrations are in `assets/diagrams/`.

## Repository structure

```text
.streamlit/          Streamlit dark theme
assets/              Application screenshots and diagrams
data/synthetic/      Generated deterministic CSV and Excel inputs
docs/                Architecture, dictionary, technical and user documentation
notebooks/           Optional exploratory work (no required notebooks)
sql/                 SQL Server schema and Azure Synapse examples
src/                 Data, database, analytics and presentation modules
tests/               Unit and integration tests
app.py               Streamlit entry point
```

## Installation and local execution

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. Sidebar controls regenerate or filter the synthetic scenario. No external service configuration is required.

## Synthetic data methodology

Seeded NumPy generators create products, operational events and dimensions. Generated values are illustrative and are not sampled from client systems. Fixed seeds make test calculations repeatable. Input files can be regenerated from the application or data-generation functions.

## Data dictionary

See `docs/DATA_DICTIONARY.md` for fields, types, relationships and validation rules.

## Testing and quality checks

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check app.py src tests
python -m pip_audit -r requirements.txt
```

Tests cover data generation, analytical calculations, database behavior and report-ready transformations. Browser validation evidence is included in the parent delivery QA reports.

## Technical limitations

The demonstration is single-user and does not implement production authentication, high-volume streaming, live road networks, forecast model selection, production notification delivery or cloud deployment. Forecasts and optimization heuristics are intentionally transparent baselines. Enterprise scripts require environment-specific review before execution.

## Future enhancements

Add authenticated workflows, production connectors, monitored orchestration, validated forecast benchmarks, formal service-level objectives and a controlled pilot with measured operational baselines.

## Author

Sital Nayee
