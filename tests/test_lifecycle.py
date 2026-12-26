import pandas as pd

from src.analytics import (
    allocate_inventory,
    compare_allocation,
    forecast_demand,
    lifecycle_status,
    replenishment,
)
from src.data import AS_OF, generate_lifecycle, ingest_batches, lifecycle_excel
from src.database import connect, load_batches, read_batches


def test_reproducible_generation():
    a = generate_lifecycle(7, 20, 4)
    b = generate_lifecycle(7, 20, 4)
    for left, right in zip(a, b):
        pd.testing.assert_frame_equal(left, right)
    assert len(a[1]) == 80


def test_ingestion_and_idempotent_database_load():
    products, batches, suppliers, _, _ = generate_lifecycle(3, 20, 4)
    clean, exceptions = ingest_batches(lifecycle_excel(products, batches, suppliers))
    db = connect()
    load_batches(db, clean)
    load_batches(db, clean)
    assert len(read_batches(db)) == 80
    assert exceptions.empty


def test_fefo_uses_earliest_expiration_not_earliest_receipt():
    batches = pd.DataFrame(
        [
            {
                "batch_id": "NEW",
                "product_id": "P",
                "received_date": pd.Timestamp("2026-01-20"),
                "expiration_date": pd.Timestamp("2026-02-01"),
                "quantity": 5,
            },
            {
                "batch_id": "OLD",
                "product_id": "P",
                "received_date": pd.Timestamp("2026-01-10"),
                "expiration_date": pd.Timestamp("2026-02-10"),
                "quantity": 5,
            },
        ]
    )
    fefo, _ = allocate_inventory(batches, {"P": 3}, "FEFO", AS_OF)
    fifo, _ = allocate_inventory(batches, {"P": 3}, "FIFO", AS_OF)
    assert fefo.batch_id.iloc[0] == "NEW"
    assert fifo.batch_id.iloc[0] == "OLD"


def test_lifecycle_allocation_forecast_and_replenishment():
    products, batches, _, demand, _ = generate_lifecycle(2, 20, 4)
    status = lifecycle_status(batches, AS_OF, 3)
    assert set(status.status).issubset({"Fresh", "At risk", "Expired"})
    assert (status.spoilage_risk.between(0, 1)).all()
    comparison = compare_allocation(
        batches, demand.groupby("product_id").quantity.sum().head(10).to_dict(), AS_OF
    )
    assert list(comparison.strategy) == ["FIFO", "FEFO"]
    assert len(forecast_demand(demand, 7)) == 7
    assert "recommended_order" in replenishment(products, batches, demand)
