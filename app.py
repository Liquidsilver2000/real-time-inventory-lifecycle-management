"""Real-Time Inventory & Lifecycle Management — synthetic local demo."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import compare_allocation, forecast_demand, lifecycle_status, replenishment
from src.data import AS_OF, generate_lifecycle, ingest_batches, lifecycle_excel
from src.database import connect, load_batches, read_batches
from src.ui import apply_theme, banner, excel_bytes, kpis, plotly_style

st.set_page_config(page_title="Inventory Lifecycle Management", page_icon="L", layout="wide")
apply_theme()
banner(
    "MISSION 03 / LIFECYCLE MANAGEMENT",
    "Real-Time Inventory & Lifecycle Management",
    "Batch traceability, freshness intelligence, FEFO allocation and expiration-aware replenishment.",
)
st.sidebar.header("Lifecycle parameters")
seed = st.sidebar.number_input("Random seed", 1, 9999, 42)
shelf = st.sidebar.slider("Baseline shelf life (days)", 4, 21, 10)
risk_days = st.sidebar.slider("At-risk threshold (days)", 1, 7, 3)
horizon = st.sidebar.slider("Forecast horizon", 7, 45, 14)
products, batches, suppliers, demand, equipment = generate_lifecycle(int(seed), shelf_life_days=shelf)
upload = st.sidebar.file_uploader("Optional lifecycle workbook", type=["xlsx"])
try:
    clean, exceptions = ingest_batches(
        upload if upload else lifecycle_excel(products, batches, suppliers), f"BATCH-{seed}"
    )
except ValueError as exc:
    st.error(str(exc))
    st.stop()
db = connect()
load_batches(db, clean)
batches = read_batches(db)
status = lifecycle_status(batches, AS_OF, risk_days)
fresh = status[status.status.eq("Fresh")].quantity.sum()
at_risk = status[status.status.eq("At risk")].quantity.sum()
expired = status[status.status.eq("Expired")].quantity.sum()
total = status.quantity.sum()
demand_map = demand.groupby("product_id").quantity.sum().div(3).round().astype(int).to_dict()
allocation_comparison = compare_allocation(batches, demand_map, AS_OF)
equipment_due = equipment.next_service <= AS_OF + pd.Timedelta(days=14)
kpis(
    [
        ("Fresh units", f"{int(fresh):,}"),
        ("At-risk units", f"{int(at_risk):,}"),
        ("Expired units", f"{int(expired):,}"),
        ("Stock valuation", f"${status.inventory_value.sum() / 1000:,.1f}k"),
        ("Maintenance due", int(equipment_due.sum())),
    ]
)
lifecycle_tab, allocation, forecast_tab, maintenance, architecture, downloads = st.tabs(
    [
        "Lifecycle intelligence",
        "FIFO vs FEFO",
        "Forecast + replenishment",
        "Equipment + suppliers",
        "Architecture",
        "Downloads",
    ]
)
with lifecycle_tab:
    c1, c2 = st.columns(2)
    c1.plotly_chart(
        plotly_style(
            px.pie(
                status,
                names="status",
                values="quantity",
                title="Inventory by lifecycle status",
                color="status",
                color_discrete_map={"Fresh": "#22C55E", "At risk": "#F59E0B", "Expired": "#EF4444"},
            )
        ),
        use_container_width=True,
    )
    aging = status.groupby("aging_bucket", observed=True).quantity.sum().reset_index()
    c2.plotly_chart(
        plotly_style(
            px.bar(
                aging,
                x="aging_bucket",
                y="quantity",
                title="Inventory aging heat profile",
                color="quantity",
                color_continuous_scale=["#22C55E", "#F59E0B", "#EF4444"],
            )
        ),
        use_container_width=True,
    )
    risk = status.sort_values(["spoilage_risk", "days_remaining"], ascending=False)
    st.dataframe(
        risk[
            ["batch_id", "product_id", "quantity", "age_days", "days_remaining", "status", "spoilage_risk"]
        ].head(100),
        use_container_width=True,
        hide_index=True,
    )
with allocation:
    st.plotly_chart(
        plotly_style(
            px.bar(
                allocation_comparison,
                x="strategy",
                y=["allocated_units", "unfilled_units"],
                barmode="group",
                title="Same demand scenario, different allocation strategy",
            )
        ),
        use_container_width=True,
    )
    st.dataframe(allocation_comparison, use_container_width=True, hide_index=True)
    st.info(
        "FEFO orders eligible batches by expiration date; FIFO uses receipt date. Expired batches are excluded from both. The comparison is synthetic and does not assert a spoilage-saving outcome."
    )
with forecast_tab:
    history = demand.groupby("date", as_index=False).quantity.sum()
    forecast = forecast_demand(demand, horizon)
    history["series"] = "Synthetic history"
    forecast = forecast.rename(columns={"forecast": "quantity"})
    forecast["series"] = "Baseline forecast"
    combined = pd.concat([history, forecast])
    st.plotly_chart(
        plotly_style(
            px.line(
                combined,
                x="date",
                y="quantity",
                color="series",
                title="Demand history and baseline trend",
                color_discrete_sequence=["#2EE9F6", "#F59E0B"],
            )
        ),
        use_container_width=True,
    )
    reorder = replenishment(products, batches, demand)
    st.dataframe(
        reorder[reorder.reorder_required][
            ["product_id", "product_name", "quantity_x", "daily_demand", "days_cover", "recommended_order"]
        ],
        use_container_width=True,
        hide_index=True,
    )
with maintenance:
    c1, c2 = st.columns(2)
    c1.dataframe(
        equipment.assign(service_due=equipment_due).sort_values("next_service"),
        use_container_width=True,
        hide_index=True,
    )
    supplier_stats = suppliers.merge(
        batches.groupby("supplier_id").quantity.sum().rename("supplied_units"), on="supplier_id"
    )
    c2.plotly_chart(
        plotly_style(
            px.scatter(
                supplier_stats,
                x="on_time_rate",
                y="quality_rate",
                size="supplied_units",
                color="lead_time_days",
                hover_name="supplier_name",
                title="Supplier quality, timeliness and lead time",
            )
        ),
        use_container_width=True,
    )
with architecture:
    st.image(str(Path(__file__).parent / "assets/diagrams/architecture.svg"), use_container_width=True)
    st.markdown(
        "Excel batches → validation → local SQLite batch ledger → lifecycle engine → FEFO/FIFO and alerts. Proposed SQL Server and Synapse mappings are provided in `sql/` and `docs/architecture/`; no cloud deployment is claimed."
    )
with downloads:
    report = f"SYNTHETIC LIFECYCLE REPORT\nAs of: {AS_OF.date()}\nFresh units: {fresh}\nAt-risk units: {at_risk}\nExpired units: {expired}\nTotal units: {total}\nShelf-life parameters are illustrative.\n"
    st.download_button(
        "Download batch lifecycle CSV",
        status.to_csv(index=False),
        "synthetic_batch_lifecycle.csv",
        "text/csv",
    )
    st.download_button(
        "Download lifecycle analytical workbook",
        excel_bytes(
            {
                "batches": status,
                "allocation": allocation_comparison,
                "forecast": forecast_demand(demand, horizon),
                "equipment": equipment,
                "suppliers": suppliers,
            }
        ),
        "inventory_lifecycle_analysis.xlsx",
    )
    st.download_button("Download lifecycle report", report, "inventory_lifecycle_report.txt", "text/plain")
