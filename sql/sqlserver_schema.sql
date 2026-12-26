-- SQL Server illustrative target schema. Review environment-specific naming before use.
CREATE TABLE ingestion_batch (
  ingestion_batch_id BIGINT IDENTITY PRIMARY KEY,
  source_hash NVARCHAR(128) NOT NULL UNIQUE,
  source_rows INT NOT NULL,
  accepted_rows INT NOT NULL,
  quarantined_rows INT NOT NULL,
  processed_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE TABLE operational_record (
  operational_record_id BIGINT IDENTITY PRIMARY KEY,
  business_key NVARCHAR(100) NOT NULL,
  payload_json NVARCHAR(MAX) NOT NULL,
  ingestion_batch_id BIGINT NOT NULL REFERENCES ingestion_batch(ingestion_batch_id),
  valid_from DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
  CONSTRAINT UQ_operational_business_key UNIQUE(business_key),
  CONSTRAINT CK_payload_json CHECK(ISJSON(payload_json)=1)
);
CREATE TABLE ingestion_exception (
  exception_id BIGINT IDENTITY PRIMARY KEY,
  ingestion_batch_id BIGINT NOT NULL REFERENCES ingestion_batch(ingestion_batch_id),
  source_row_number INT NOT NULL,
  reason_code NVARCHAR(100) NOT NULL,
  raw_payload_json NVARCHAR(MAX) NULL
);
-- Production pattern: hash source files, stage typed rows, reconcile counts, then MERGE in a transaction.
