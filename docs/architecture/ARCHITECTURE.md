# Architecture

## Executable demonstration

Synthetic sources are processed by deterministic Python functions, validated and passed to a local analytical store. Streamlit renders operational views directly from calculated data. Downloads are produced in memory.

## Proposed enterprise mapping

Source files land in controlled storage. Orchestrated Python ingestion writes staged and validated rows to SQL Server. Idempotent merges maintain system-of-record tables and lineage. Azure Data Factory or Synapse pipelines move curated increments to Azure Synapse dedicated or serverless SQL pools. Dimensional views serve Power BI.

## Controls

Batch identifiers, source hashes, row-count reconciliation, rejection reasons and processing timestamps support auditability. Production deployment would add managed identities, Key Vault, private networking, role-based access, log retention and data-quality alerts.

## Non-goals

This repository does not claim that enterprise components were deployed for a client. It provisions no cloud resource and includes no secrets.
