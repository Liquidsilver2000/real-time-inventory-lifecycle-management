"""Lifecycle application visual system."""

from io import BytesIO

import pandas as pd
import streamlit as st


def apply_theme():
    st.markdown(
        """<style>.stApp{background:#0a1f1a;color:#F4F7FF}.block-container{max-width:1450px;padding-top:2rem}.ops-banner{padding:26px 30px;border:1px solid rgba(245,158,11,.35);background:linear-gradient(135deg,#0a1f1a,#111d18)}.ops-kicker{font:12px monospace;letter-spacing:.18em;color:#F59E0B}.ops-title{font-size:36px;font-weight:650;margin:8px 0}.ops-sub{color:#A9B3C8}.disclosure{font:12px monospace;color:#F5C66B;border:1px solid rgba(245,158,11,.35);padding:12px;margin:12px 0 24px}.kpi-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}.kpi{border:1px solid rgba(34,197,94,.2);background:#0d1c18;padding:18px}.kpi span{display:block;color:#A9B3C8;font:11px monospace;text-transform:uppercase}.kpi strong{display:block;color:#22C55E;font-size:27px;margin-top:6px}.stDownloadButton>button{border:1px solid #22C55E;background:#0d1c18;color:#F4F7FF;min-height:44px}@media(max-width:800px){.kpi-grid{grid-template-columns:repeat(2,1fr)}.ops-title{font-size:28px}}</style>""",
        unsafe_allow_html=True,
    )


def banner(kicker, title, subtitle):
    st.markdown(
        f'<div class="ops-banner"><div class="ops-kicker">{kicker}</div><div class="ops-title">{title}</div><div class="ops-sub">{subtitle}</div></div><div class="disclosure">SYNTHETIC LIFECYCLE SIMULATION — EXAMPLE PERIODS, NOT ACTUAL PRODUCT EXPIRATION SPECIFICATIONS</div>',
        unsafe_allow_html=True,
    )


def kpis(items):
    st.markdown(
        '<div class="kpi-grid">'
        + "".join(f'<div class="kpi"><span>{a}</span><strong>{b}</strong></div>' for a, b in items)
        + "</div>",
        unsafe_allow_html=True,
    )


def plotly_style(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0a1f1a",
        plot_bgcolor="#0d1915",
        font={"color": "#DCE5F4"},
        margin={"l": 35, "r": 20, "t": 55, "b": 35},
        legend={"orientation": "h"},
    )
    return fig


def excel_bytes(sheets: dict[str, pd.DataFrame]):
    out = BytesIO()
    with pd.ExcelWriter(out, engine="xlsxwriter") as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
    return out.getvalue()
