"""Synthetic batch-level perishable inventory and workbook ingestion."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd

AS_OF = pd.Timestamp("2026-01-31")
REQUIRED = {
    "batch_id",
    "product_id",
    "supplier_id",
    "received_date",
    "expiration_date",
    "quantity",
    "unit_cost",
}


def generate_lifecycle(
    seed: int = 42, products: int = 90, batches_per_product: int = 5, shelf_life_days: int = 10
):
    rng = np.random.default_rng(seed)
    product_frame = pd.DataFrame(
        {
            "product_id": [f"PRD-{i:04d}" for i in range(1, products + 1)],
            "product_name": [f"Synthetic perishable product {i:03d}" for i in range(1, products + 1)],
            "category": rng.choice(["Bait", "Packaging", "Additive", "Equipment part"], products),
            "reorder_point": rng.integers(30, 100, products),
            "shelf_life_days": shelf_life_days,
        }
    )
    suppliers = pd.DataFrame(
        {
            "supplier_id": [f"SUP-{i:03d}" for i in range(1, 9)],
            "supplier_name": [f"Synthetic Lifecycle Supplier {i}" for i in range(1, 9)],
            "lead_time_days": rng.integers(1, 14, 8),
            "on_time_rate": rng.uniform(0.8, 0.99, 8).round(3),
            "quality_rate": rng.uniform(0.9, 1, 8).round(3),
        }
    )
    rows = []
    for product_index, product in product_frame.iterrows():
        for batch_index in range(batches_per_product):
            received = AS_OF - pd.Timedelta(days=int(rng.integers(0, 22)))
            shelf = max(3, shelf_life_days + int(rng.integers(-2, 3)))
            rows.append(
                {
                    "batch_id": f"BAT-{product_index + 1:04d}-{batch_index + 1:02d}",
                    "product_id": product.product_id,
                    "supplier_id": rng.choice(suppliers.supplier_id),
                    "received_date": received,
                    "expiration_date": received + pd.Timedelta(days=shelf),
                    "quantity": int(rng.integers(15, 150)),
                    "unit_cost": round(float(rng.uniform(2, 40)), 2),
                }
            )
    batches = pd.DataFrame(rows)
    dates = pd.date_range(AS_OF - pd.Timedelta(days=44), periods=45)
    demand = pd.DataFrame(
        {
            "date": np.repeat(dates, products),
            "product_id": np.tile(product_frame.product_id, 45),
            "quantity": rng.poisson(rng.uniform(0.5, 4, (45, products))).astype(int).ravel(),
        }
    )
    equipment = pd.DataFrame(
        {
            "equipment_id": [f"EQ-{i:03d}" for i in range(1, 19)],
            "equipment_type": rng.choice(["Refrigeration", "Pump", "Aerator", "Forklift"], 18),
            "last_service": AS_OF - pd.to_timedelta(rng.integers(5, 120, 18), unit="D"),
            "service_interval_days": rng.choice([30, 60, 90], 18),
            "status": "Operational",
        }
    )
    equipment["next_service"] = equipment.last_service + pd.to_timedelta(
        equipment.service_interval_days, unit="D"
    )
    return product_frame, batches, suppliers, demand, equipment


def lifecycle_excel(products, batches, suppliers):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        products.to_excel(writer, sheet_name="products", index=False)
        batches.to_excel(writer, sheet_name="batches", index=False)
        suppliers.to_excel(writer, sheet_name="suppliers", index=False)
    return output.getvalue()


def ingest_batches(source, batch_id="BATCH-001"):
    if isinstance(source, bytes):
        source = BytesIO(source)
    frame = pd.read_excel(source, sheet_name="batches")
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    frame = frame.copy()
    frame["batch_id"] = frame.batch_id.astype(str).str.upper().str.strip()
    for col in ["received_date", "expiration_date"]:
        frame[col] = pd.to_datetime(frame[col], errors="coerce")
    for col in ["quantity", "unit_cost"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    errors = pd.Series("", index=frame.index, dtype=str)
    errors += (
        frame[["received_date", "expiration_date", "quantity", "unit_cost"]]
        .isna()
        .any(axis=1)
        .map({True: "INVALID_TYPE;", False: ""})
    )
    errors += (frame[["quantity", "unit_cost"]] < 0).any(axis=1).map({True: "NEGATIVE_VALUE;", False: ""})
    errors += (frame.expiration_date <= frame.received_date).map({True: "INVALID_EXPIRATION;", False: ""})
    errors += frame.duplicated("batch_id", keep=False).map({True: "DUPLICATE_BATCH;", False: ""})
    clean = frame[errors.eq("")].copy()
    clean["source_batch_id"] = batch_id
    exceptions = frame[errors.ne("")].copy()
    exceptions["reason_code"] = errors[errors.ne("")]
    exceptions["source_batch_id"] = batch_id
    return clean.reset_index(drop=True), exceptions.reset_index(drop=True)


def write_sources(directory: str | Path, seed=42):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    frames = generate_lifecycle(seed)
    for name, frame in zip(["products", "batches", "suppliers", "demand_history", "equipment"], frames):
        frame.to_csv(directory / f"{name}.csv", index=False)
    (directory / "lifecycle_inventory.xlsx").write_bytes(lifecycle_excel(*frames[:3]))
