"""SQLite batch ledger for the executable local demonstration."""

import sqlite3

import pandas as pd

SCHEMA = """CREATE TABLE IF NOT EXISTS inventory_batch(
 batch_id TEXT PRIMARY KEY,product_id TEXT NOT NULL,supplier_id TEXT NOT NULL,received_date TEXT NOT NULL,
 expiration_date TEXT NOT NULL,quantity INTEGER CHECK(quantity>=0),unit_cost REAL CHECK(unit_cost>=0),source_batch_id TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_batch_product_expiry ON inventory_batch(product_id,expiration_date);"""


def connect():
    return sqlite3.connect(":memory:")


def load_batches(connection, clean):
    connection.executescript(SCHEMA)
    frame = clean.copy()
    for col in ["received_date", "expiration_date"]:
        frame[col] = frame[col].astype(str)
    connection.executemany(
        """INSERT INTO inventory_batch(batch_id,product_id,supplier_id,received_date,expiration_date,quantity,unit_cost,source_batch_id) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(batch_id) DO UPDATE SET quantity=excluded.quantity,expiration_date=excluded.expiration_date,source_batch_id=excluded.source_batch_id""",
        frame[
            [
                "batch_id",
                "product_id",
                "supplier_id",
                "received_date",
                "expiration_date",
                "quantity",
                "unit_cost",
                "source_batch_id",
            ]
        ].itertuples(index=False, name=None),
    )
    connection.commit()


def read_batches(connection):
    frame = pd.read_sql_query("SELECT * FROM inventory_batch", connection)
    for col in ["received_date", "expiration_date"]:
        frame[col] = pd.to_datetime(frame[col])
    return frame
