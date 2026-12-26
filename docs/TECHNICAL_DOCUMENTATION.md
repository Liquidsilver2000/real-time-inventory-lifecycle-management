# Technical Documentation

## Scope

Synthetic batch-level perishable inventory with FIFO/FEFO allocation, expiration risk, forecasting and replenishment analytics.

## Design

`src/data.py` owns deterministic generation and input validation. `src/analytics.py` contains pure analytical functions suitable for unit testing. Where used, `src/database.py` provides embedded SQLite persistence and idempotent loading. `src/ui.py` contains shared visual formatting. `app.py` orchestrates sidebar parameters and views.

## Analytical integrity

Calculations use generated inputs and explicit assumptions. Forecasts are baseline trend estimates rather than production models. Exceptions remain visible rather than being silently discarded. Demonstration metrics must not be represented as measured client improvements.

## Local and enterprise targets

The executable local path avoids external dependencies. SQL Server files illustrate relational constraints and merge patterns; Synapse files illustrate external source and curated analytical views. They are not automatically executed by the application.

## Limitations

See README technical limitations. Production implementation requires security design, source profiling, workload testing, reconciliation, monitoring and user acceptance.
