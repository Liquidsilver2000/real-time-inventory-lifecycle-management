"""Expiration-aware lifecycle, allocation, forecasting and risk calculations."""

from __future__ import annotations

import numpy as np
import pandas as pd


def lifecycle_status(batches: pd.DataFrame, as_of: pd.Timestamp, risk_days: int = 3):
    result = batches.copy()
    result["age_days"] = (pd.Timestamp(as_of) - result.received_date).dt.days
    result["days_remaining"] = (result.expiration_date - pd.Timestamp(as_of)).dt.days
    result["status"] = np.select(
        [result.days_remaining < 0, result.days_remaining <= risk_days],
        ["Expired", "At risk"],
        default="Fresh",
    )
    result["aging_bucket"] = pd.cut(
        result.age_days, [-1, 3, 7, 14, 10000], labels=["0–3 days", "4–7 days", "8–14 days", "15+ days"]
    )
    result["inventory_value"] = result.quantity * result.unit_cost
    result["spoilage_risk"] = np.select(
        [result.status.eq("Expired"), result.status.eq("At risk")],
        [1.0, np.clip(1 - result.days_remaining / (risk_days + 1), 0.05, 0.95)],
        default=0.02,
    )
    return result


def allocate_inventory(
    batches: pd.DataFrame, demand: dict[str, int], strategy="FEFO", as_of=pd.Timestamp("2026-01-31")
):
    eligible = batches[batches.expiration_date > pd.Timestamp(as_of)].copy()
    sort_columns = [
        "product_id",
        "expiration_date" if strategy.upper() == "FEFO" else "received_date",
        "batch_id",
    ]
    eligible = eligible.sort_values(sort_columns)
    remaining = {k: int(v) for k, v in demand.items()}
    allocations = []
    for batch in eligible.itertuples():
        needed = remaining.get(batch.product_id, 0)
        if needed <= 0:
            continue
        allocated = min(needed, int(batch.quantity))
        remaining[batch.product_id] -= allocated
        allocations.append(
            {
                "batch_id": batch.batch_id,
                "product_id": batch.product_id,
                "strategy": strategy.upper(),
                "quantity": allocated,
                "expiration_date": batch.expiration_date,
            }
        )
    return pd.DataFrame(
        allocations, columns=["batch_id", "product_id", "strategy", "quantity", "expiration_date"]
    ), remaining


def compare_allocation(batches: pd.DataFrame, demand: dict[str, int], as_of=pd.Timestamp("2026-01-31")):
    rows = []
    for strategy in ["FIFO", "FEFO"]:
        allocations, unfilled = allocate_inventory(batches, demand, strategy, as_of)
        batches.merge(allocations[["batch_id", "quantity"]], on="batch_id", suffixes=("_stock", "_allocated"))
        expired_exposure = batches[
            (batches.expiration_date <= pd.Timestamp(as_of)) & batches.product_id.isin(demand)
        ].quantity.sum()
        rows.append(
            {
                "strategy": strategy,
                "allocated_units": int(allocations.quantity.sum()),
                "unfilled_units": int(sum(unfilled.values())),
                "batches_used": int(allocations.batch_id.nunique()),
                "expired_stock_units": int(expired_exposure),
                "allocation_earliest_expiration": allocations.expiration_date.min()
                if len(allocations)
                else pd.NaT,
            }
        )
    return pd.DataFrame(rows)


def forecast_demand(demand: pd.DataFrame, horizon=14):
    daily = demand.groupby("date", as_index=False).quantity.sum().sort_values("date")
    x = np.arange(len(daily))
    slope, intercept = np.polyfit(x, daily.quantity, 1)
    forecast = np.maximum(0, intercept + slope * np.arange(len(daily), len(daily) + horizon))
    return pd.DataFrame(
        {
            "date": pd.date_range(daily.date.max() + pd.Timedelta(days=1), periods=horizon),
            "forecast": forecast.round(1),
        }
    )


def replenishment(products, batches, demand):
    stock = batches.groupby("product_id", as_index=False).quantity.sum()
    usage = demand.groupby("product_id", as_index=False).quantity.sum()
    frame = products.merge(stock, on="product_id", how="left").merge(usage, on="product_id", how="left")
    frame["quantity_x"] = frame.quantity_x.fillna(0)
    frame["quantity_y"] = frame.quantity_y.fillna(0)
    frame["daily_demand"] = frame.quantity_y / 45
    frame["days_cover"] = frame.quantity_x / frame.daily_demand.replace(0, np.nan)
    frame["reorder_required"] = (frame.quantity_x <= frame.reorder_point) | (frame.days_cover < 7)
    frame["recommended_order"] = np.where(
        frame.reorder_required, (frame.reorder_point * 2 - frame.quantity_x).clip(lower=0), 0
    )
    return frame
