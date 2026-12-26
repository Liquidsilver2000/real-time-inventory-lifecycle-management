# Data Dictionary

All fields describe synthetic demonstration records. Primary keys are stable generated identifiers; timestamps are ISO-compatible.

| Entity | Important fields | Types and rules |
|---|---|---|
| Source records | `id`, business keys, event dates | IDs required and unique within their entity; dates parseable |
| Quantitative measures | quantities, costs, rates, distances | Numeric; quantities non-negative unless a signed transaction |
| Synthetic lineage | `source_batch_id`, generator seed | Required where applicable; supports reproducibility and audit checks |
| Analytical outputs | forecast, risk, recommendation | Calculated fields, not source facts or verified business outcomes |

Project-specific columns are documented in `TECHNICAL_DOCUMENTATION.md` and visible in the downloadable datasets. No field contains personal, confidential or live client information.
