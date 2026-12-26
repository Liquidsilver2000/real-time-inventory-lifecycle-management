-- Illustrative Azure Synapse serverless SQL examples; not executed by the local application.
-- Configure an approved external data source and managed-identity credential first.
CREATE VIEW curated.operational_records AS
SELECT business_key, JSON_VALUE(payload_json, '$.status') AS status, valid_from
FROM dbo.operational_record;
GO
SELECT business_key, status, COUNT(*) AS record_count
FROM curated.operational_records
GROUP BY business_key, status;
GO
-- Production: use approved external tables, partition-aware paths and curated dimensional models.
