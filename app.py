"""Online Retail — Business Sales Performance Analytics Dashboard (Streamlit + Plotly)."""

from __future__ import annotations

from pathlib import Path
import datetime as dt
import html

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from analysis import (
    compute_full_report_metrics,
    compute_kpis,
    country_performance,
    customer_behavior,
    filter_transactions,
    item_category_breakdown,
    market_distribution,
    monthly_performance,
    returns_analysis,
    revenue_by_day_of_week,
    revenue_by_hour,
    top_international_markets,
    top_products,
)
from data_cleaning import CleaningSummary, clean_retail_data

# ---------------------------------------------------------------------------
# Page & Theme Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Online Retail BI | Business Sales Performance Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BG_DARK = "#0F172A"
CARD_BG = "#1E293B"
BORDER_COLOR = "#334155"
ACCENT_PRIMARY = "#2DD4BF"
ACCENT_SECONDARY = "#60A5FA"
ACCENT_AMBER = "#F59E0B"
ACCENT_CORAL = "#F87171"
ACCENT_VIOLET = "#A78BFA"
TEXT_PRIMARY = "#F8FAFC"
TEXT_SECONDARY = "#CBD5E1"
TEXT_MUTED = "#94A3B8"

CHART_PALETTE = [
    ACCENT_PRIMARY,
    ACCENT_SECONDARY,
    ACCENT_VIOLET,
    ACCENT_AMBER,
    "#34D399",
    "#38BDF8",
    "#FB7185",
    "#FBBF24",
]

PAGES = [
    "Executive Overview",
    "Sales and Revenue Analysis",
    "Product Performance",
    "Geographic Analysis",
    "Customer Analysis",
    "Returns and Cancellations",
    "Business Insights and Recommendations",
    "Data Quality and Methodology",
]

MONTH_NAMES = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "May",
    6: "Jun",
    7: "Jul",
    8: "Aug",
    9: "Sep",
    10: "Oct",
    11: "Nov",
    12: "Dec",
}

CHOROPLETH_COUNTRY_MAP = {
    "EIRE": "Ireland",
    "USA": "United States",
    "RSA": "South Africa",
}

DATA_PATH = Path(__file__).parent / "data.csv"


def inject_custom_css() -> None:
    """Apply cohesive dark-navy BI styling across cards, sidebar, typography, and tables."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}

        .stApp {{
            background-color: {BG_DARK};
            color: {TEXT_PRIMARY};
        }}

        section[data-testid="stSidebar"] {{
            background-color: #0B1222;
            border-right: 1px solid {BORDER_COLOR};
        }}

        section[data-testid="stSidebar"] .stMarkdown h1,
        section[data-testid="stSidebar"] .stMarkdown h2,
        section[data-testid="stSidebar"] .stMarkdown h3 {{
            color: {TEXT_PRIMARY};
        }}

        .block-container {{
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1480px;
        }}

        /* Top Header Bar */
        .bi-header {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER_COLOR};
            border-left: 4px solid {ACCENT_PRIMARY};
            border-radius: 10px;
            padding: 1.1rem 1.4rem;
            margin-bottom: 1.15rem;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 0.75rem;
        }}
        .bi-header-title {{
            font-size: 1.38rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 0;
            letter-spacing: -0.015em;
        }}
        .bi-header-subtitle {{
            font-size: 0.87rem;
            color: {TEXT_MUTED};
            margin-top: 0.25rem;
        }}
        .bi-badge-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}
        .bi-badge {{
            background-color: rgba(45, 212, 191, 0.12);
            color: {ACCENT_PRIMARY};
            border: 1px solid rgba(45, 212, 191, 0.35);
            border-radius: 999px;
            padding: 0.28rem 0.72rem;
            font-size: 0.76rem;
            font-weight: 600;
            white-space: nowrap;
        }}
        .bi-badge-secondary {{
            background-color: rgba(96, 165, 250, 0.12);
            color: {ACCENT_SECONDARY};
            border: 1px solid rgba(96, 165, 250, 0.35);
        }}
        .bi-badge-amber {{
            background-color: rgba(245, 158, 11, 0.12);
            color: {ACCENT_AMBER};
            border: 1px solid rgba(245, 158, 11, 0.35);
        }}

        /* KPI Cards */
        .kpi-card {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER_COLOR};
            border-top: 3px solid {ACCENT_PRIMARY};
            border-radius: 10px;
            padding: 0.95rem 1.05rem;
            height: 100%;
            box-sizing: border-box;
        }}
        .kpi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {TEXT_MUTED};
            margin-bottom: 0.35rem;
        }}
        .kpi-value {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            font-variant-numeric: tabular-nums;
            line-height: 1.2;
        }}
        .kpi-sub {{
            font-size: 0.78rem;
            color: {TEXT_SECONDARY};
            margin-top: 0.35rem;
            line-height: 1.35;
        }}

        /* Section Headers & Panels */
        .section-title {{
            font-size: 1.06rem;
            font-weight: 600;
            color: {TEXT_PRIMARY};
            margin: 1.25rem 0 0.2rem 0;
            letter-spacing: -0.01em;
        }}
        .section-subtitle {{
            font-size: 0.84rem;
            color: {TEXT_MUTED};
            margin-bottom: 0.75rem;
        }}

        .callout-box {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER_COLOR};
            border-left: 4px solid {ACCENT_SECONDARY};
            border-radius: 8px;
            padding: 0.8rem 1rem;
            margin: 0.5rem 0 1rem 0;
            font-size: 0.86rem;
            color: {TEXT_SECONDARY};
            line-height: 1.48;
        }}
        .callout-warn {{
            border-left-color: {ACCENT_AMBER};
            background-color: rgba(245, 158, 11, 0.08);
        }}
        .callout-teal {{
            border-left-color: {ACCENT_PRIMARY};
        }}

        .insight-card {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER_COLOR};
            border-radius: 10px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.75rem;
            height: 100%;
        }}
        .insight-num {{
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: {ACCENT_PRIMARY};
            margin-bottom: 0.25rem;
        }}
        .insight-title {{
            font-size: 0.96rem;
            font-weight: 600;
            color: {TEXT_PRIMARY};
            margin-bottom: 0.35rem;
        }}
        .insight-body {{
            font-size: 0.85rem;
            color: {TEXT_SECONDARY};
            line-height: 1.5;
        }}

        /* Radio Sidebar Navigation Polish */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 8px;
            padding: 0.42rem 0.65rem;
            margin-bottom: 0.15rem;
            transition: background-color 0.15s ease;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
            background-color: rgba(45, 212, 191, 0.08);
            border-color: rgba(45, 212, 191, 0.25);
        }}

        /* Divider */
        hr {{
            border-color: {BORDER_COLOR};
            margin: 1rem 0;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Caching & Formatting Helpers
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading and cleaning 541,909 retail transactions...")
def load_cached_data(csv_path_str: str, file_mtime: float):
    """Load and clean dataset once per file modification timestamp."""
    _ = file_mtime  # cache key invalidation hook
    cleaned = clean_retail_data(csv_path_str)
    return cleaned.sales_df, cleaned.returns_df, cleaned.invalid_df, cleaned.summary


def fmt_gbp(val: float, decimals: int = 0) -> str:
    if val is None or pd.isna(val):
        return "£0"
    if decimals == 0:
        return f"£{val:,.0f}"
    return f"£{val:,.{decimals}f}"


def fmt_int(val: int | float) -> str:
    if val is None or pd.isna(val):
        return "0"
    return f"{int(round(val)):,}"


def fmt_pct(val: float | None, decimals: int = 1, signed: bool = False) -> str:
    if val is None or pd.isna(val):
        return "N/A"
    sign = "+" if signed and val > 0 else ""
    return f"{sign}{val:.{decimals}f}%"


def render_kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str = ACCENT_PRIMARY,
) -> None:
    """Render a consistent KPI card with dark slate surface and tabular figures."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_sub = html.escape(subtext)
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top-color: {accent};">
            <div class="kpi-label">{safe_label}</div>
            <div class="kpi-value">{safe_value}</div>
            <div class="kpi-sub">{safe_sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="section-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(
            f'<div class="section-subtitle">{html.escape(subtitle)}</div>',
            unsafe_allow_html=True,
        )


def render_callout(title: str, body: str, tone: str = "info") -> None:
    cls = "callout-box"
    if tone == "warning":
        cls += " callout-warn"
    elif tone == "teal":
        cls += " callout-teal"
    st.markdown(
        f'<div class="{cls}"><strong>{html.escape(title)}:</strong> {html.escape(body)}</div>',
        unsafe_allow_html=True,
    )


def style_plotly(
    fig: go.Figure,
    height: int = 380,
    title: str | None = None,
    show_legend: bool = True,
    margin_l: int = 45,
    margin_r: int = 20,
    margin_t: int = 46,
    margin_b: int = 45,
) -> go.Figure:
    """Apply consistent dark-navy BI styling and clean hover tooltips to Plotly figures."""
    fig.update_layout(
        title=dict(
            text=title or "",
            font=dict(size=15, color=TEXT_PRIMARY, family="Inter, Segoe UI, sans-serif"),
            x=0.01,
            xanchor="left",
        ),
        height=height,
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(
            family="Inter, Segoe UI, sans-serif",
            size=12,
            color=TEXT_SECONDARY,
        ),
        showlegend=show_legend,
        legend=dict(
            bgcolor="rgba(15, 23, 42, 0.45)",
            bordercolor=BORDER_COLOR,
            borderwidth=1,
            font=dict(size=11, color=TEXT_SECONDARY),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
        ),
        hoverlabel=dict(
            bgcolor=BG_DARK,
            bordercolor=ACCENT_PRIMARY,
            font=dict(color=TEXT_PRIMARY, size=12, family="Inter, Segoe UI, sans-serif"),
        ),
        margin=dict(l=margin_l, r=margin_r, t=margin_t, b=margin_b),
    )
    fig.update_xaxes(
        gridcolor="rgba(148, 163, 184, 0.12)",
        linecolor=BORDER_COLOR,
        tickfont=dict(color=TEXT_MUTED, size=11),
        title_font=dict(color=TEXT_SECONDARY, size=12),
        zeroline=False,
    )
    fig.update_yaxes(
        gridcolor="rgba(148, 163, 184, 0.14)",
        linecolor=BORDER_COLOR,
        tickfont=dict(color=TEXT_MUTED, size=11),
        title_font=dict(color=TEXT_SECONDARY, size=12),
        zeroline=False,
    )
    return fig


def render_chart_card(fig: go.Figure, key: str) -> None:
    st.plotly_chart(fig, width="stretch", theme=None, key=key)


# ---------------------------------------------------------------------------
# Sidebar Filters & Session State Management
# ---------------------------------------------------------------------------
def init_filter_state(min_date: dt.date, max_date: dt.date) -> None:
    defaults = {
        "nav_page": PAGES[0],
        "filter_date_range": (min_date, max_date),
        "filter_years": [],
        "filter_months": [],
        "filter_markets": [],
        "filter_countries": [],
        "filter_products": [],
        "filter_merch_only": False,
        "prepared_csv_bytes": None,
        "prepared_csv_sig": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_filters(min_date: dt.date, max_date: dt.date) -> None:
    st.session_state["filter_date_range"] = (min_date, max_date)
    st.session_state["filter_years"] = []
    st.session_state["filter_months"] = []
    st.session_state["filter_markets"] = []
    st.session_state["filter_countries"] = []
    st.session_state["filter_products"] = []
    st.session_state["filter_merch_only"] = False
    st.session_state["prepared_csv_bytes"] = None
    st.session_state["prepared_csv_sig"] = None


def render_sidebar(
    sales_df: pd.DataFrame,
    min_date: dt.date,
    max_date: dt.date,
) -> tuple[str, dict]:
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 0.4rem 0 0.8rem 0; border-bottom: 1px solid {BORDER_COLOR}; margin-bottom: 0.8rem;">
                <div style="font-size: 0.72rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: {ACCENT_PRIMARY};">
                    Future Interns · Task 1
                </div>
                <div style="font-size: 1.12rem; font-weight: 700; color: {TEXT_PRIMARY}; margin-top: 0.15rem;">
                    Online Retail BI
                </div>
                <div style="font-size: 0.78rem; color: {TEXT_MUTED};">
                    Sales Performance Analytics
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div style="font-size:0.74rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;color:{TEXT_MUTED};margin-bottom:0.3rem;">Navigation</div>',
            unsafe_allow_html=True,
        )
        page = st.radio(
            "Navigation",
            options=PAGES,
            key="nav_page",
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown(
            f'<div style="font-size:0.74rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;color:{TEXT_MUTED};margin-bottom:0.45rem;">Interactive Filters</div>',
            unsafe_allow_html=True,
        )

        date_val = st.date_input(
            "Date Range",
            min_value=min_date,
            max_value=max_date,
            key="filter_date_range",
        )
        if isinstance(date_val, tuple) and len(date_val) == 2:
            date_range = date_val
        elif isinstance(date_val, (list,)) and len(date_val) == 2:
            date_range = (date_val[0], date_val[1])
        else:
            single_d = date_val[0] if isinstance(date_val, (tuple, list)) else date_val
            date_range = (single_d, single_d)

        available_years = sorted(sales_df["Year"].unique().tolist())
        years = st.multiselect("Year", options=available_years, key="filter_years")

        available_months = sorted(sales_df["Month"].unique().tolist())
        months = st.multiselect(
            "Month",
            options=available_months,
            format_func=lambda m: f"{m:02d} — {MONTH_NAMES.get(m, str(m))}",
            key="filter_months",
        )

        available_markets = ["Domestic (UK)", "International"]
        markets = st.multiselect("Market", options=available_markets, key="filter_markets")

        country_opts = (
            sales_df.groupby("Country", observed=True)["Revenue"]
            .sum()
            .sort_values(ascending=False)
            .index.astype(str)
            .tolist()
        )
        countries = st.multiselect("Country", options=country_opts, key="filter_countries")

        product_opts = (
            sales_df.groupby("ProductName", observed=True)["Revenue"]
            .sum()
            .sort_values(ascending=False)
            .index.astype(str)
            .tolist()
        )
        products = st.multiselect(
            "Product",
            options=product_opts,
            key="filter_products",
            placeholder="All products (type to search)",
        )

        merch_only = st.checkbox(
            "Exclude Postage & Service Charges",
            key="filter_merch_only",
            help="When enabled, restricts KPIs and charts to physical merchandise SKUs only.",
        )

        st.button(
            "Reset All Filters",
            on_click=reset_filters,
            args=(min_date, max_date),
            width="stretch",
            type="secondary",
        )

    filters = {
        "date_range": date_range,
        "years": years,
        "months": months,
        "markets": markets,
        "countries": countries,
        "products": products,
        "merchandise_only": merch_only,
    }
    return page, filters


def render_export_sidebar(filtered_sales: pd.DataFrame, filters: dict) -> None:
    """Render filtered CSV download in sidebar without slowing down normal filter reruns."""
    export_cols = [
        "InvoiceNo",
        "StockCodeNormalized",
        "ProductName",
        "ItemCategory",
        "Quantity",
        "InvoiceDate",
        "UnitPrice",
        "Revenue",
        "CustomerID",
        "Country",
        "Market",
    ]
    with st.sidebar:
        st.markdown("---")
        st.markdown(
            f'<div style="font-size:0.74rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;color:{TEXT_MUTED};margin-bottom:0.35rem;">Export Filtered Data</div>',
            unsafe_allow_html=True,
        )
        row_count = len(filtered_sales)
        if row_count == 0:
            st.caption("No rows available for export under current filters.")
            return

        sig = (
            row_count,
            str(filters["date_range"]),
            tuple(filters["years"]),
            tuple(filters["months"]),
            tuple(filters["markets"]),
            tuple(filters["countries"]),
            tuple(filters["products"]),
            filters["merchandise_only"],
        )

        if row_count <= 25_000:
            csv_bytes = (
                filtered_sales[export_cols].to_csv(index=False).encode("utf-8-sig")
            )
            st.download_button(
                label=f"Download Filtered CSV ({row_count:,} rows)",
                data=csv_bytes,
                file_name="online_retail_filtered.csv",
                mime="text/csv",
                width="stretch",
            )
        else:
            if st.session_state.get("prepared_csv_sig") != sig:
                if st.button(
                    f"Prepare Filtered CSV ({row_count:,} rows)",
                    width="stretch",
                ):
                    with st.spinner("Generating CSV export..."):
                        st.session_state["prepared_csv_bytes"] = (
                            filtered_sales[export_cols]
                            .to_csv(index=False)
                            .encode("utf-8-sig")
                        )
                        st.session_state["prepared_csv_sig"] = sig
            if (
                st.session_state.get("prepared_csv_sig") == sig
                and st.session_state.get("prepared_csv_bytes") is not None
            ):
                st.download_button(
                    label=f"Download Ready CSV ({row_count:,} rows)",
                    data=st.session_state["prepared_csv_bytes"],
                    file_name="online_retail_filtered.csv",
                    mime="text/csv",
                    width="stretch",
                    type="primary",
                )


def render_empty_state(min_date: dt.date, max_date: dt.date, returns_count: int) -> None:
    st.markdown(
        f"""
        <div class="callout-box callout-warn" style="padding: 1.35rem 1.5rem; margin-top: 1rem;">
            <div style="font-size: 1.05rem; font-weight: 700; color: {TEXT_PRIMARY}; margin-bottom: 0.35rem;">
                No Positive Sales Match the Current Filter Selection
            </div>
            <div style="color: {TEXT_SECONDARY}; font-size: 0.9rem;">
                Adjust or reset your sidebar filters (Date Range, Year, Month, Market, Country, or Product).
                Matching cancellation/return rows under these filters: <strong>{returns_count:,}</strong>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.button(
        "Reset All Filters to Full Dataset",
        on_click=reset_filters,
        args=(min_date, max_date),
        type="primary",
    )


# ---------------------------------------------------------------------------
# Page Renderers
# ---------------------------------------------------------------------------
def page_executive_overview(
    sales_df: pd.DataFrame,
    returns_df: pd.DataFrame,
    kpis: dict,
    summary: CleaningSummary,
) -> None:
    render_section_header(
        "Executive Performance Summary",
        "Core commercial KPIs computed dynamically from cleaned positive sales and credit-note cancellations.",
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Gross Revenue",
            fmt_gbp(kpis["total_gross_revenue"]),
            f"Merchandise: {fmt_gbp(kpis['merchandise_revenue'])} | Net: {fmt_gbp(kpis['net_revenue'])}",
            ACCENT_PRIMARY,
        )
    with c2:
        render_kpi_card(
            "Total Orders",
            fmt_int(kpis["total_orders"]),
            f"{fmt_int(kpis['total_quantity_sold'])} units sold across {kpis['total_countries']} countries",
            ACCENT_SECONDARY,
        )
    with c3:
        render_kpi_card(
            "Average Order Value",
            fmt_gbp(kpis["average_order_value"], 2),
            f"Active SKUs: {fmt_int(kpis['total_products'])} ({fmt_int(kpis['total_merchandise_products'])} merch)",
            ACCENT_PRIMARY,
        )
    with c4:
        render_kpi_card(
            "Unique Identified Customers",
            fmt_int(kpis["unique_customers"]),
            f"Drive {fmt_pct(kpis['identified_revenue_share_pct'])} of gross revenue (guest orders retained)",
            ACCENT_SECONDARY,
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        mom_val = fmt_pct(kpis["latest_complete_mom_pct"], signed=True)
        mom_sub = (
            f"Latest complete month ({kpis['latest_complete_month']}) | Avg MoM: {fmt_pct(kpis['avg_complete_mom_pct'], signed=True)}"
            if kpis["latest_complete_month"]
            else "Requires 2+ complete months for MoM growth"
        )
        render_kpi_card("Monthly Revenue Growth", mom_val, mom_sub, ACCENT_PRIMARY)
    with c6:
        render_kpi_card(
            "Domestic Share (UK)",
            fmt_pct(kpis["domestic_share_pct"]),
            f"{fmt_gbp(kpis['domestic_revenue'])} gross UK sales",
            ACCENT_SECONDARY,
        )
    with c7:
        render_kpi_card(
            "International Share",
            fmt_pct(kpis["international_share_pct"]),
            f"{fmt_gbp(kpis['international_revenue'])} across non-UK markets",
            ACCENT_VIOLET,
        )
    with c8:
        render_kpi_card(
            "Cancellations & Credits",
            fmt_gbp(kpis["cancellation_value"]),
            f"{fmt_pct(kpis['cancellation_rate_pct'])} of gross revenue ({fmt_int(kpis['cancellation_orders'])} C-invoices)",
            ACCENT_CORAL,
        )

    monthly = monthly_performance(sales_df, returns_df)
    if (monthly["IsPartialMonth"]).any():
        render_callout(
            "Incomplete Month Notice (Dec 2011)",
            f"Dataset coverage ends on {summary.date_max}. December 2011 contains only 9 days (Dec 1–9) and is highlighted separately so it is not compared as a full calendar month.",
            tone="warning",
        )

    col_left, col_right = st.columns([1.65, 1.0])
    with col_left:
        render_section_header(
            "Monthly Gross Revenue & Order Trajectory",
            "Bars show gross revenue (£); line shows order count. Partial month (Dec 2011) is styled in amber.",
        )
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        bar_colors = [
            ACCENT_AMBER if p else ACCENT_PRIMARY for p in monthly["IsPartialMonth"]
        ]
        fig.add_trace(
            go.Bar(
                x=monthly["MonthDisplay"],
                y=monthly["Revenue"],
                name="Gross Revenue (£)",
                marker_color=bar_colors,
                customdata=np.stack(
                    [
                        monthly["Orders"],
                        monthly["AOV"],
                        monthly["CancellationValue"],
                    ],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Gross Revenue: £%{y:,.2f}<br>"
                    "Orders: %{customdata[0]:,}<br>"
                    "AOV: £%{customdata[1]:,.2f}<br>"
                    "Cancellations: £%{customdata[2]:,.2f}<extra></extra>"
                ),
            ),
            secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(
                x=monthly["MonthDisplay"],
                y=monthly["Orders"],
                name="Orders",
                mode="lines+markers",
                line=dict(color=ACCENT_SECONDARY, width=2.5),
                marker=dict(size=7, color=ACCENT_SECONDARY),
                hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
            ),
            secondary_y=True,
        )
        fig.update_yaxes(title_text="Gross Revenue (£)", tickprefix="£", secondary_y=False)
        fig.update_yaxes(title_text="Orders", showgrid=False, secondary_y=True)
        style_plotly(fig, height=390, margin_t=36)
        render_chart_card(fig, "exec_monthly_combo")

    with col_right:
        render_section_header(
            "Domestic vs International Revenue",
            "Revenue concentration across UK and export markets.",
        )
        mkt_df = market_distribution(sales_df)
        fig_mkt = go.Figure(
            go.Pie(
                labels=mkt_df["Market"],
                values=mkt_df["Revenue"],
                hole=0.62,
                marker=dict(
                    colors=[
                        ACCENT_PRIMARY if m == "Domestic (UK)" else ACCENT_SECONDARY
                        for m in mkt_df["Market"]
                    ],
                    line=dict(color=BG_DARK, width=2),
                ),
                textinfo="percent+label",
                textfont=dict(color=TEXT_PRIMARY, size=12),
                customdata=np.stack([mkt_df["Orders"], mkt_df["AOV"]], axis=-1),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Revenue: £%{value:,.2f} (%{percent})<br>"
                    "Orders: %{customdata[0]:,}<br>"
                    "AOV: £%{customdata[1]:,.2f}<extra></extra>"
                ),
            )
        )
        style_plotly(fig_mkt, height=390, show_legend=False, margin_l=15, margin_r=15, margin_t=36)
        render_chart_card(fig_mkt, "exec_market_donut")

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        render_section_header(
            "Top 10 Merchandise Products by Revenue",
            "Excludes postage and service fees for true product ranking.",
        )
        top_rev = top_products(sales_df, metric="Revenue", n=10, merchandise_only=True)
        if top_rev.empty:
            st.info("No merchandise items match the active filters.")
        else:
            top_rev_plot = top_rev.iloc[::-1]
            fig_p = go.Figure(
                go.Bar(
                    x=top_rev_plot["Revenue"],
                    y=top_rev_plot["ProductName"],
                    orientation="h",
                    marker_color=ACCENT_PRIMARY,
                    customdata=np.stack(
                        [
                            top_rev_plot["StockCodeNormalized"],
                            top_rev_plot["Quantity"],
                            top_rev_plot["Orders"],
                            top_rev_plot["RevenueSharePct"],
                        ],
                        axis=-1,
                    ),
                    hovertemplate=(
                        "<b>%{y}</b> (SKU: %{customdata[0]})<br>"
                        "Revenue: £%{x:,.2f}<br>"
                        "Units Sold: %{customdata[1]:,}<br>"
                        "Orders: %{customdata[2]:,}<br>"
                        "Share of Merch Revenue: %{customdata[3]:.2f}%<extra></extra>"
                    ),
                )
            )
            fig_p.update_xaxes(title_text="Gross Revenue (£)", tickprefix="£")
            style_plotly(fig_p, height=390, show_legend=False, margin_l=190, margin_t=25)
            render_chart_card(fig_p, "exec_top_products")

    with col_b2:
        render_section_header(
            "Top 10 International Markets",
            "Leading non-UK export countries by gross revenue.",
        )
        intl = top_international_markets(sales_df, n=10)
        if intl.empty:
            st.info("No international transactions in the current filter selection.")
        else:
            intl_plot = intl.iloc[::-1]
            fig_i = go.Figure(
                go.Bar(
                    x=intl_plot["Revenue"],
                    y=intl_plot["Country"],
                    orientation="h",
                    marker_color=ACCENT_SECONDARY,
                    customdata=np.stack(
                        [intl_plot["Orders"], intl_plot["AOV"], intl_plot["Customers"]],
                        axis=-1,
                    ),
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Revenue: £%{x:,.2f}<br>"
                        "Orders: %{customdata[0]:,}<br>"
                        "AOV: £%{customdata[1]:,.2f}<br>"
                        "Identified Customers: %{customdata[2]:,}<extra></extra>"
                    ),
                )
            )
            fig_i.update_xaxes(title_text="Gross Revenue (£)", tickprefix="£")
            style_plotly(fig_i, height=390, show_legend=False, margin_l=110, margin_t=25)
            render_chart_card(fig_i, "exec_top_intl")


def page_sales_and_revenue(sales_df: pd.DataFrame, returns_df: pd.DataFrame) -> None:
    render_section_header(
        "Sales & Revenue Temporal Performance",
        "Analyze monthly trends, MoM revenue growth (complete months), day-of-week cadence, and revenue composition.",
    )

    monthly = monthly_performance(sales_df, returns_df)
    cat_df = item_category_breakdown(sales_df)

    c1, c2 = st.columns([1.45, 1.0])
    with c1:
        render_section_header(
            "Monthly Revenue & MoM Growth Rate (%)",
            "MoM growth is omitted for partial months (Dec 2011) to prevent misleading drops.",
        )
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Scatter(
                x=monthly["MonthDisplay"],
                y=monthly["Revenue"],
                name="Gross Revenue (£)",
                mode="lines+markers",
                line=dict(color=ACCENT_PRIMARY, width=3),
                marker=dict(
                    size=8,
                    color=[
                        ACCENT_AMBER if p else ACCENT_PRIMARY
                        for p in monthly["IsPartialMonth"]
                    ],
                ),
                hovertemplate="<b>%{x}</b><br>Gross Revenue: £%{y:,.2f}<extra></extra>",
            ),
            secondary_y=False,
        )
        mom_colors = [
            ACCENT_CORAL if (pd.notna(v) and v < 0) else ACCENT_SECONDARY
            for v in monthly["MoM_Growth_Pct"]
        ]
        fig.add_trace(
            go.Bar(
                x=monthly["MonthDisplay"],
                y=monthly["MoM_Growth_Pct"],
                name="MoM Growth (%)",
                marker_color=mom_colors,
                opacity=0.65,
                hovertemplate="<b>%{x}</b><br>MoM Growth: %{y:+.1f}%<extra></extra>",
            ),
            secondary_y=True,
        )
        fig.update_yaxes(title_text="Gross Revenue (£)", tickprefix="£", secondary_y=False)
        fig.update_yaxes(title_text="MoM Growth (%)", ticksuffix="%", showgrid=False, secondary_y=True)
        style_plotly(fig, height=390, margin_t=36)
        render_chart_card(fig, "sales_monthly_mom")

    with c2:
        render_section_header(
            "Revenue Composition: Merchandise vs Fees",
            "Separating physical merchandise from postage, carriage, and manual service charges.",
        )
        fig_cat = go.Figure(
            go.Bar(
                x=cat_df["ItemCategory"],
                y=cat_df["Revenue"],
                marker_color=[CHART_PALETTE[i % len(CHART_PALETTE)] for i in range(len(cat_df))],
                customdata=np.stack(
                    [cat_df["LineItems"], cat_df["Orders"], cat_df["RevenueSharePct"]],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Revenue: £%{y:,.2f} (%{customdata[2]:.2f}%)<br>"
                    "Line Items: %{customdata[0]:,}<br>"
                    "Orders: %{customdata[1]:,}<extra></extra>"
                ),
            )
        )
        fig_cat.update_yaxes(title_text="Gross Revenue (£)", tickprefix="£")
        style_plotly(fig_cat, height=390, show_legend=False, margin_t=36)
        render_chart_card(fig_cat, "sales_item_cat")

    c3, c4 = st.columns(2)
    with c3:
        render_section_header(
            "Monthly Order Volume & Average Order Value",
            "Track order cadence alongside basket size (£/order).",
        )
        fig_ord = make_subplots(specs=[[{"secondary_y": True}]])
        fig_ord.add_trace(
            go.Bar(
                x=monthly["MonthDisplay"],
                y=monthly["Orders"],
                name="Total Orders",
                marker_color=[
                    ACCENT_AMBER if p else ACCENT_SECONDARY
                    for p in monthly["IsPartialMonth"]
                ],
                hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_ord.add_trace(
            go.Scatter(
                x=monthly["MonthDisplay"],
                y=monthly["AOV"],
                name="Average Order Value (£)",
                mode="lines+markers",
                line=dict(color=ACCENT_PRIMARY, width=2.5),
                hovertemplate="<b>%{x}</b><br>AOV: £%{y:,.2f}<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_ord.update_yaxes(title_text="Orders", secondary_y=False)
        fig_ord.update_yaxes(title_text="AOV (£)", tickprefix="£", showgrid=False, secondary_y=True)
        style_plotly(fig_ord, height=370, margin_t=36)
        render_chart_card(fig_ord, "sales_monthly_orders_aov")

    with c4:
        render_section_header(
            "Revenue & Orders by Day of the Week",
            "Operational dispatch pattern across Monday–Sunday.",
        )
        dow = revenue_by_day_of_week(sales_df)
        fig_dow = make_subplots(specs=[[{"secondary_y": True}]])
        fig_dow.add_trace(
            go.Bar(
                x=dow["DayOfWeek"].astype(str),
                y=dow["Revenue"],
                name="Revenue (£)",
                marker_color=ACCENT_PRIMARY,
                customdata=np.stack([dow["Orders"], dow["AOV"], dow["RevenueSharePct"]], axis=-1),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Revenue: £%{y:,.2f} (%{customdata[2]:.1f}%)<br>"
                    "Orders: %{customdata[0]:,}<br>"
                    "AOV: £%{customdata[1]:,.2f}<extra></extra>"
                ),
            ),
            secondary_y=False,
        )
        fig_dow.add_trace(
            go.Scatter(
                x=dow["DayOfWeek"].astype(str),
                y=dow["Orders"],
                name="Orders",
                mode="lines+markers",
                line=dict(color=ACCENT_SECONDARY, width=2.5),
                hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_dow.update_yaxes(title_text="Revenue (£)", tickprefix="£", secondary_y=False)
        fig_dow.update_yaxes(title_text="Orders", showgrid=False, secondary_y=True)
        style_plotly(fig_dow, height=370, margin_t=36)
        render_chart_card(fig_dow, "sales_dow")

    render_section_header(
        "Hourly Order & Revenue Profile",
        "Intraday transaction concentration (UTC/UK warehouse billing timestamps).",
    )
    hourly = revenue_by_hour(sales_df)
    fig_hr = go.Figure(
        go.Bar(
            x=hourly["Hour"],
            y=hourly["Revenue"],
            marker_color=ACCENT_SECONDARY,
            customdata=hourly["Orders"],
            hovertemplate=(
                "<b>Hour %{x:02d}:00</b><br>"
                "Revenue: £%{y:,.2f}<br>"
                "Orders: %{customdata:,}<extra></extra>"
            ),
        )
    )
    fig_hr.update_xaxes(title_text="Hour of Day (0–23)", dtick=1)
    fig_hr.update_yaxes(title_text="Revenue (£)", tickprefix="£")
    style_plotly(fig_hr, height=310, show_legend=False, margin_t=25)
    render_chart_card(fig_hr, "sales_hourly")


def page_product_performance(sales_df: pd.DataFrame) -> None:
    render_section_header(
        "Product Portfolio Performance",
        "Identify top revenue-generating and high-volume SKUs. Toggle postage/service items on or off.",
    )

    include_non_merch = st.toggle(
        "Include Postage, Carriage & Service Charges in Product Rankings",
        value=False,
        help="Postage codes like DOTCOM POSTAGE (£206k) and POSTAGE (£77k) are excluded by default so physical merchandise products are ranked clearly.",
    )
    merch_flag = not include_non_merch

    top_rev = top_products(sales_df, metric="Revenue", n=10, merchandise_only=merch_flag)
    top_qty = top_products(sales_df, metric="Quantity", n=10, merchandise_only=merch_flag)

    if top_rev.empty:
        st.info("No products match the current filter and category scope.")
        return

    c1, c2 = st.columns(2)
    with c1:
        render_section_header("Top 10 Products by Revenue (£)")
        df_r = top_rev.iloc[::-1]
        fig_r = go.Figure(
            go.Bar(
                x=df_r["Revenue"],
                y=df_r["ProductName"],
                orientation="h",
                marker_color=ACCENT_PRIMARY,
                customdata=np.stack(
                    [df_r["StockCodeNormalized"], df_r["Quantity"], df_r["Orders"], df_r["AvgUnitPrice"]],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{y}</b> (SKU: %{customdata[0]})<br>"
                    "Revenue: £%{x:,.2f}<br>"
                    "Quantity Sold: %{customdata[1]:,}<br>"
                    "Orders: %{customdata[2]:,}<br>"
                    "Avg Realized Price: £%{customdata[3]:,.2f}<extra></extra>"
                ),
            )
        )
        fig_r.update_xaxes(title_text="Gross Revenue (£)", tickprefix="£")
        style_plotly(fig_r, height=420, show_legend=False, margin_l=200, margin_t=20)
        render_chart_card(fig_r, "prod_top_rev")

    with c2:
        render_section_header("Top 10 Products by Quantity Sold (Units)")
        df_q = top_qty.iloc[::-1]
        fig_q = go.Figure(
            go.Bar(
                x=df_q["Quantity"],
                y=df_q["ProductName"],
                orientation="h",
                marker_color=ACCENT_SECONDARY,
                customdata=np.stack(
                    [df_q["StockCodeNormalized"], df_q["Revenue"], df_q["Orders"], df_q["AvgUnitPrice"]],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{y}</b> (SKU: %{customdata[0]})<br>"
                    "Units Sold: %{x:,}<br>"
                    "Revenue: £%{customdata[1]:,.2f}<br>"
                    "Orders: %{customdata[2]:,}<br>"
                    "Avg Realized Price: £%{customdata[3]:,.2f}<extra></extra>"
                ),
            )
        )
        fig_q.update_xaxes(title_text="Units Sold")
        style_plotly(fig_q, height=420, show_legend=False, margin_l=200, margin_t=20)
        render_chart_card(fig_q, "prod_top_qty")

    render_section_header(
        "Volume vs Revenue Matrix (Top 60 Products)",
        "Bubble size reflects order frequency; highlights bulk wholesale SKUs vs high-margin-price items.",
    )
    top_60 = top_products(sales_df, metric="Revenue", n=60, merchandise_only=merch_flag)
    fig_scat = px.scatter(
        top_60,
        x="Quantity",
        y="Revenue",
        size="Orders",
        color="ItemCategory",
        color_discrete_sequence=CHART_PALETTE,
        hover_name="ProductName",
        hover_data={
            "StockCodeNormalized": True,
            "Orders": ":,",
            "AvgUnitPrice": ":£,.2f",
            "Revenue": ":£,.2f",
            "Quantity": ":,",
        },
    )
    fig_scat.update_xaxes(title_text="Total Units Sold")
    fig_scat.update_yaxes(title_text="Gross Revenue (£)", tickprefix="£")
    style_plotly(fig_scat, height=390, margin_t=30)
    render_chart_card(fig_scat, "prod_scatter")

    render_section_header("Top 50 Products Detailed Table")
    top_50 = top_products(sales_df, metric="Revenue", n=50, merchandise_only=merch_flag)
    st.dataframe(
        top_50,
        width="stretch",
        hide_index=True,
        column_config={
            "StockCodeNormalized": st.column_config.TextColumn("SKU"),
            "ProductName": st.column_config.TextColumn("Product Description"),
            "ItemCategory": st.column_config.TextColumn("Category"),
            "Revenue": st.column_config.NumberColumn("Revenue (£)", format="£%,.2f"),
            "Quantity": st.column_config.NumberColumn("Units Sold", format="%d"),
            "Orders": st.column_config.NumberColumn("Orders", format="%d"),
            "AvgUnitPrice": st.column_config.NumberColumn("Avg Price (£)", format="£%,.2f"),
            "RevenueSharePct": st.column_config.NumberColumn("Rev Share (%)", format="%.2f%%"),
        },
    )


def page_geographic_analysis(sales_df: pd.DataFrame) -> None:
    render_section_header(
        "Geographic & Market Performance",
        "Compare Domestic (UK) scale against international expansion markets across 38 territories.",
    )

    countries_df = country_performance(sales_df)
    mkt_df = market_distribution(sales_df)
    intl_top = top_international_markets(sales_df, n=10)

    c1, c2 = st.columns([1.55, 1.0])
    with c1:
        render_section_header(
            "Global Revenue Distribution Map",
            "Hover any country for revenue, orders, and AOV. (Non-ISO territories like Channel Islands/Unspecified appear in tables below.)",
        )
        map_df = countries_df.copy()
        map_df["MapCountry"] = (
            map_df["Country"].astype(str).replace(CHOROPLETH_COUNTRY_MAP)
        )
        map_df = map_df[
            ~map_df["MapCountry"].isin(["Channel Islands", "European Community", "Unspecified"])
        ]
        if not map_df.empty:
            fig_map = px.choropleth(
                map_df,
                locations="MapCountry",
                locationmode="country names",
                color=np.log10(map_df["Revenue"].clip(lower=1)),
                hover_name="Country",
                hover_data={
                    "Revenue": ":£,.2f",
                    "Orders": ":,",
                    "AOV": ":£,.2f",
                    "MapCountry": False,
                },
                color_continuous_scale=["#1E293B", "#0EA5E9", "#2DD4BF"],
            )
            fig_map.update_geos(
                bgcolor=CARD_BG,
                lakecolor=BG_DARK,
                landcolor="#273549",
                subunitcolor=BORDER_COLOR,
                countrycolor=BORDER_COLOR,
                showframe=False,
                projection_type="natural earth",
            )
            fig_map.update_coloraxes(showscale=False)
            style_plotly(fig_map, height=400, show_legend=False, margin_l=5, margin_r=5, margin_t=20, margin_b=10)
            render_chart_card(fig_map, "geo_choropleth")
        else:
            st.info("No mappable countries in the current selection.")

    with c2:
        render_section_header(
            "Domestic vs International Split",
            "Revenue, order count, and basket size comparison.",
        )
        fig_mkt = go.Figure(
            go.Bar(
                x=mkt_df["Market"],
                y=mkt_df["Revenue"],
                marker_color=[
                    ACCENT_PRIMARY if m == "Domestic (UK)" else ACCENT_SECONDARY
                    for m in mkt_df["Market"]
                ],
                text=[fmt_gbp(v) for v in mkt_df["Revenue"]],
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY),
                customdata=np.stack([mkt_df["Orders"], mkt_df["AOV"], mkt_df["RevenueSharePct"]], axis=-1),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Revenue: £%{y:,.2f} (%{customdata[2]:.1f}%)<br>"
                    "Orders: %{customdata[0]:,}<br>"
                    "AOV: £%{customdata[1]:,.2f}<extra></extra>"
                ),
            )
        )
        fig_mkt.update_yaxes(title_text="Gross Revenue (£)", tickprefix="£")
        style_plotly(fig_mkt, height=400, show_legend=False, margin_t=30)
        render_chart_card(fig_mkt, "geo_market_bar")

    c3, c4 = st.columns(2)
    with c3:
        render_section_header("Top 10 Countries by Revenue (All Markets)")
        top10_all = countries_df.head(10).iloc[::-1]
        fig_c = go.Figure(
            go.Bar(
                x=top10_all["Revenue"],
                y=top10_all["Country"].astype(str),
                orientation="h",
                marker_color=[
                    ACCENT_PRIMARY if str(c) == "United Kingdom" else ACCENT_SECONDARY
                    for c in top10_all["Country"]
                ],
                customdata=np.stack([top10_all["Orders"], top10_all["RevenueSharePct"]], axis=-1),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Revenue: £%{x:,.2f} (%{customdata[1]:.2f}%)<br>"
                    "Orders: %{customdata[0]:,}<extra></extra>"
                ),
            )
        )
        fig_c.update_xaxes(title_text="Gross Revenue (£)", tickprefix="£")
        style_plotly(fig_c, height=390, show_legend=False, margin_l=125, margin_t=20)
        render_chart_card(fig_c, "geo_top10_all")

    with c4:
        render_section_header("Top 10 International Markets (Excl. UK)")
        if intl_top.empty:
            st.info("No international markets in the active filter selection.")
        else:
            intl_plot = intl_top.iloc[::-1]
            fig_i = go.Figure(
                go.Bar(
                    x=intl_plot["Revenue"],
                    y=intl_plot["Country"].astype(str),
                    orientation="h",
                    marker_color=ACCENT_VIOLET,
                    customdata=np.stack(
                        [intl_plot["Orders"], intl_plot["AOV"], intl_plot["Customers"]],
                        axis=-1,
                    ),
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Revenue: £%{x:,.2f}<br>"
                        "Orders: %{customdata[0]:,}<br>"
                        "AOV: £%{customdata[1]:,.2f}<br>"
                        "Customers: %{customdata[2]:,}<extra></extra>"
                    ),
                )
            )
            fig_i.update_xaxes(title_text="Gross Revenue (£)", tickprefix="£")
            style_plotly(fig_i, height=390, show_legend=False, margin_l=125, margin_t=20)
            render_chart_card(fig_i, "geo_top10_intl")

    render_section_header("Complete Country Performance Table")
    st.dataframe(
        countries_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Country": st.column_config.TextColumn("Country / Territory"),
            "Market": st.column_config.TextColumn("Market"),
            "Revenue": st.column_config.NumberColumn("Revenue (£)", format="£%,.2f"),
            "Orders": st.column_config.NumberColumn("Orders", format="%d"),
            "Quantity": st.column_config.NumberColumn("Units Sold", format="%d"),
            "Customers": st.column_config.NumberColumn("Identified Customers", format="%d"),
            "AOV": st.column_config.NumberColumn("AOV (£)", format="£%,.2f"),
            "RevenueSharePct": st.column_config.NumberColumn("Share (%)", format="%.2f%%"),
        },
    )


def page_customer_analysis(sales_df: pd.DataFrame, kpis: dict) -> None:
    render_section_header(
        "Customer Purchase Behaviour & Segmentation",
        "Customer retention, order frequency distribution, and identified vs. unidentified transaction coverage.",
    )

    cust = customer_behavior(sales_df)
    cdf = cust["customer_df"]
    id_split = cust["identified_vs_guest"]
    rep_df = cust["repeat_summary"]
    freq_df = cust["frequency_buckets"]

    if not cdf.empty:
        n_top = max(1, int(np.ceil(len(cdf) * 0.10)))
        top10_share = (
            float(cdf.sort_values("Revenue", ascending=False).head(n_top)["Revenue"].sum())
            / float(cdf["Revenue"].sum())
            * 100.0
        )
        repeat_rate = float((cdf["Orders"] >= 2).mean() * 100.0)
        med_spend = float(cdf["Revenue"].median())
    else:
        top10_share = 0.0
        repeat_rate = 0.0
        med_spend = 0.0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Unique Identified Customers",
            fmt_int(len(cdf)),
            f"Identified share: {fmt_pct(kpis['identified_revenue_share_pct'])} of gross revenue",
            ACCENT_PRIMARY,
        )
    with c2:
        render_kpi_card(
            "Repeat Purchase Rate",
            fmt_pct(repeat_rate),
            "Share of identified customers with 2+ distinct orders",
            ACCENT_SECONDARY,
        )
    with c3:
        render_kpi_card(
            "Median Customer Spend",
            fmt_gbp(med_spend, 2),
            f"Mean spend: {fmt_gbp(cdf['Revenue'].mean() if not cdf.empty else 0.0, 2)}",
            ACCENT_PRIMARY,
        )
    with c4:
        render_kpi_card(
            "Top 10% Customer Share",
            fmt_pct(top10_share),
            "Identified revenue generated by top decile of buyers",
            ACCENT_VIOLET,
        )

    render_callout(
        "CustomerID Retention Policy",
        "Transactions without a CustomerID are retained in all revenue KPIs so gross sales are never understated, while customer-level frequency and RFM-style metrics are calculated strictly across identified CustomerIDs.",
        tone="teal",
    )

    col1, col2 = st.columns(2)
    with col1:
        render_section_header(
            "Order Frequency Distribution",
            "Customer count vs total revenue across order frequency tiers.",
        )
        if freq_df.empty:
            st.info("No identified customers match the active filters.")
        else:
            fig_f = make_subplots(specs=[[{"secondary_y": True}]])
            fig_f.add_trace(
                go.Bar(
                    x=freq_df["OrderFrequencyBucket"].astype(str),
                    y=freq_df["Customers"],
                    name="Customers",
                    marker_color=ACCENT_SECONDARY,
                    hovertemplate="<b>%{x}</b><br>Customers: %{y:,}<extra></extra>",
                ),
                secondary_y=False,
            )
            fig_f.add_trace(
                go.Scatter(
                    x=freq_df["OrderFrequencyBucket"].astype(str),
                    y=freq_df["Revenue"],
                    name="Revenue (£)",
                    mode="lines+markers",
                    line=dict(color=ACCENT_PRIMARY, width=3),
                    hovertemplate="<b>%{x}</b><br>Revenue: £%{y:,.2f}<extra></extra>",
                ),
                secondary_y=True,
            )
            fig_f.update_yaxes(title_text="Customers", secondary_y=False)
            fig_f.update_yaxes(title_text="Revenue (£)", tickprefix="£", showgrid=False, secondary_y=True)
            style_plotly(fig_f, height=380, margin_t=36)
            render_chart_card(fig_f, "cust_freq_buckets")

    with col2:
        render_section_header(
            "Identified vs Unidentified (Guest) Revenue",
            "Revenue contribution of tracked accounts vs anonymous orders.",
        )
        fig_id = go.Figure(
            go.Pie(
                labels=id_split["CustomerType"],
                values=id_split["Revenue"],
                hole=0.6,
                marker=dict(
                    colors=[ACCENT_PRIMARY, ACCENT_AMBER],
                    line=dict(color=BG_DARK, width=2),
                ),
                textinfo="percent+label",
                textfont=dict(color=TEXT_PRIMARY),
                customdata=np.stack([id_split["Orders"], id_split["LineItems"]], axis=-1),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Revenue: £%{value:,.2f} (%{percent})<br>"
                    "Orders: %{customdata[0]:,}<br>"
                    "Line Items: %{customdata[1]:,}<extra></extra>"
                ),
            )
        )
        style_plotly(fig_id, height=380, show_legend=False, margin_l=15, margin_r=15, margin_t=36)
        render_chart_card(fig_id, "cust_id_donut")

    if not cdf.empty:
        col3, col4 = st.columns([1.0, 1.35])
        with col3:
            render_section_header("Buyer Segment Revenue Share")
            fig_seg = go.Figure(
                go.Bar(
                    x=rep_df["CustomerSegment"],
                    y=rep_df["Revenue"],
                    marker_color=[ACCENT_PRIMARY, ACCENT_SECONDARY, ACCENT_VIOLET][: len(rep_df)],
                    customdata=np.stack([rep_df["Customers"], rep_df["RevenueSharePct"]], axis=-1),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Revenue: £%{y:,.2f} (%{customdata[1]:.1f}%)<br>"
                        "Customers: %{customdata[0]:,}<extra></extra>"
                    ),
                )
            )
            fig_seg.update_yaxes(title_text="Revenue (£)", tickprefix="£")
            style_plotly(fig_seg, height=380, show_legend=False, margin_t=30)
            render_chart_card(fig_seg, "cust_segments")

        with col4:
            render_section_header(
                "Customer Spend vs Order Frequency",
                "Highlights wholesale/trade accounts driving disproportionate revenue.",
            )
            plot_cdf = cdf.sort_values("Revenue", ascending=False).head(600)
            fig_sc = px.scatter(
                plot_cdf,
                x="Orders",
                y="Revenue",
                color="Segment",
                size="DistinctProducts",
                color_discrete_sequence=[ACCENT_PRIMARY, ACCENT_SECONDARY, ACCENT_AMBER],
                hover_name="CustomerID",
                hover_data={
                    "Orders": ":,",
                    "Revenue": ":£,.2f",
                    "AOV": ":£,.2f",
                    "RecencyDays": True,
                },
            )
            fig_sc.update_xaxes(title_text="Orders Placed")
            fig_sc.update_yaxes(title_text="Total Spend (£)", tickprefix="£")
            style_plotly(fig_sc, height=380, margin_t=36)
            render_chart_card(fig_sc, "cust_scatter")

        render_section_header("Top 15 Identified Customers by Revenue")
        st.dataframe(
            cust["top_customers"][
                ["CustomerID", "Segment", "Revenue", "Orders", "Quantity", "DistinctProducts", "AOV", "RecencyDays"]
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "CustomerID": st.column_config.TextColumn("Customer ID"),
                "Segment": st.column_config.TextColumn("Segment"),
                "Revenue": st.column_config.NumberColumn("Total Spend (£)", format="£%,.2f"),
                "Orders": st.column_config.NumberColumn("Orders", format="%d"),
                "Quantity": st.column_config.NumberColumn("Units", format="%d"),
                "DistinctProducts": st.column_config.NumberColumn("Unique SKUs", format="%d"),
                "AOV": st.column_config.NumberColumn("AOV (£)", format="£%,.2f"),
                "RecencyDays": st.column_config.NumberColumn("Recency (Days)", format="%d"),
            },
        )


def page_returns_and_cancellations(
    sales_df: pd.DataFrame, returns_df: pd.DataFrame, kpis: dict
) -> None:
    render_section_header(
        "Returns, Cancellations & Fee Credit Analysis",
        "Inspect C-prefixed credit notes separately from gross positive sales to expose product returns vs accounting/fee reversals.",
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Cancelled Value",
            fmt_gbp(kpis["cancellation_value"]),
            "Absolute £ value of C-prefixed invoices",
            ACCENT_CORAL,
        )
    with c2:
        render_kpi_card(
            "Cancellation Orders",
            fmt_int(kpis["cancellation_orders"]),
            f"Compared against {fmt_int(kpis['total_orders'])} positive orders",
            ACCENT_AMBER,
        )
    with c3:
        render_kpi_card(
            "Cancellation Rate (% Rev)",
            fmt_pct(kpis["cancellation_rate_pct"], 2),
            "Cancelled value / Gross sales revenue",
            ACCENT_CORAL,
        )
    with c4:
        render_kpi_card(
            "Net Revenue After Credits",
            fmt_gbp(kpis["net_revenue"]),
            "Gross sales minus C-prefixed cancellations",
            ACCENT_PRIMARY,
        )

    if returns_df.empty:
        st.info("No cancellation records match the active filter selection.")
        return

    monthly = monthly_performance(sales_df, returns_df)
    ret = returns_analysis(sales_df, returns_df)

    col1, col2 = st.columns([1.45, 1.0])
    with col1:
        render_section_header(
            "Monthly Cancellation Value & Rate (%)",
            "Spikes in Jan 2011 and Dec 2011 reflect large single-order bulk reversals.",
        )
        fig_m = make_subplots(specs=[[{"secondary_y": True}]])
        fig_m.add_trace(
            go.Bar(
                x=monthly["MonthDisplay"],
                y=monthly["CancellationValue"],
                name="Cancelled Value (£)",
                marker_color=ACCENT_CORAL,
                hovertemplate="<b>%{x}</b><br>Cancelled: £%{y:,.2f}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_m.add_trace(
            go.Scatter(
                x=monthly["MonthDisplay"],
                y=monthly["CancellationRatePct"],
                name="Cancellation Rate (%)",
                mode="lines+markers",
                line=dict(color=ACCENT_AMBER, width=2.5),
                hovertemplate="<b>%{x}</b><br>Rate: %{y:.2f}%<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_m.update_yaxes(title_text="Cancelled Value (£)", tickprefix="£", secondary_y=False)
        fig_m.update_yaxes(title_text="Cancellation Rate (%)", ticksuffix="%", showgrid=False, secondary_y=True)
        style_plotly(fig_m, height=380, margin_t=36)
        render_chart_card(fig_m, "ret_monthly")

    with col2:
        render_section_header(
            "Cancellations by Item Category",
            "Nearly half of credit-note value stems from Service/Fee entries rather than physical product returns.",
        )
        by_cat = ret["by_category"]
        fig_cat = go.Figure(
            go.Pie(
                labels=by_cat["ItemCategory"],
                values=by_cat["CancelledValue"],
                hole=0.58,
                marker=dict(
                    colors=[ACCENT_CORAL, ACCENT_AMBER, ACCENT_SECONDARY],
                    line=dict(color=BG_DARK, width=2),
                ),
                textinfo="percent+label",
                textfont=dict(color=TEXT_PRIMARY),
                customdata=np.stack([by_cat["CancelledOrders"], by_cat["CancelledUnits"]], axis=-1),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Value: £%{value:,.2f} (%{percent})<br>"
                    "C-Invoices: %{customdata[0]:,}<br>"
                    "Units: %{customdata[1]:,}<extra></extra>"
                ),
            )
        )
        style_plotly(fig_cat, height=380, show_legend=False, margin_l=15, margin_r=15, margin_t=36)
        render_chart_card(fig_cat, "ret_cat_donut")

    col3, col4 = st.columns(2)
    with col3:
        render_section_header("Top Cancelled Items / Fee Entries by Value (£)")
        top_c = ret["top_cancelled_products"].head(12).iloc[::-1]
        fig_tc = go.Figure(
            go.Bar(
                x=top_c["CancelledValue"],
                y=top_c["ProductName"],
                orientation="h",
                marker_color=[
                    ACCENT_AMBER if cat != "Merchandise" else ACCENT_CORAL
                    for cat in top_c["ItemCategory"]
                ],
                customdata=np.stack(
                    [top_c["ItemCategory"], top_c["CancelledUnits"], top_c["CancelledOrders"]],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Category: %{customdata[0]}<br>"
                    "Cancelled Value: £%{x:,.2f}<br>"
                    "Units: %{customdata[1]:,}<br>"
                    "C-Invoices: %{customdata[2]:,}<extra></extra>"
                ),
            )
        )
        fig_tc.update_xaxes(title_text="Cancelled Value (£)", tickprefix="£")
        style_plotly(fig_tc, height=400, show_legend=False, margin_l=205, margin_t=20)
        render_chart_card(fig_tc, "ret_top_items")

    with col4:
        render_section_header("Country Cancellation Exposure (Top 10 by Value)")
        c_cntry = ret["by_country"].head(10).iloc[::-1]
        fig_cc = go.Figure(
            go.Bar(
                x=c_cntry["CancelledValue"],
                y=c_cntry["Country"].astype(str),
                orientation="h",
                marker_color=ACCENT_SECONDARY,
                customdata=np.stack(
                    [c_cntry["CancellationRatePct"], c_cntry["CancelledOrders"]],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Cancelled Value: £%{x:,.2f}<br>"
                    "Cancellation Rate: %{customdata[0]:.2f}%<br>"
                    "C-Invoices: %{customdata[1]:,}<extra></extra>"
                ),
            )
        )
        fig_cc.update_xaxes(title_text="Cancelled Value (£)", tickprefix="£")
        style_plotly(fig_cc, height=400, show_legend=False, margin_l=125, margin_t=20)
        render_chart_card(fig_cc, "ret_top_countries")


def page_business_insights(
    sales_df: pd.DataFrame, returns_df: pd.DataFrame, summary: CleaningSummary
) -> None:
    render_section_header(
        "Executive Business Insights & Strategic Recommendations",
        "All figures below are dynamically calculated from the active dataset scope—no hardcoded assumptions.",
    )

    m = compute_full_report_metrics(sales_df, returns_df, summary)
    k = m["kpis"]
    cm = m["complete_months"]
    top_prod_r = m["top_prod_rev"]
    top_prod_q = m["top_prod_qty"]
    intl = m["intl_top"]
    dow = m["dow"]
    ret_cat = m["returns"]["by_category"]
    guest_row = m["customer_metrics"]["identified_vs_guest"]
    rep_sum = m["customer_metrics"]["repeat_summary"]

    peak_m = cm.loc[cm["Revenue"].idxmax()] if not cm.empty else None
    trough_m = cm.loc[cm["Revenue"].idxmin()] if not cm.empty else None
    best_dow = dow.loc[dow["Revenue"].idxmax()] if not dow.empty else None
    sat_row = dow[dow["DayOfWeek"] == "Saturday"]
    sat_orders = int(sat_row["Orders"].iloc[0]) if not sat_row.empty else 0

    top1_prod = top_prod_r.iloc[0] if not top_prod_r.empty else None
    top1_qty = top_prod_q.iloc[0] if not top_prod_q.empty else None
    top3_intl = intl.head(3) if not intl.empty else pd.DataFrame()
    top3_intl_share = (
        float(top3_intl["Revenue"].sum()) / k["international_revenue"] * 100.0
        if k["international_revenue"] > 0 and not top3_intl.empty
        else 0.0
    )

    guest_rev = 0.0
    guest_share = 0.0
    if not guest_row.empty:
        g_match = guest_row[guest_row["CustomerType"] == "Unidentified / Guest"]
        if not g_match.empty:
            guest_rev = float(g_match["Revenue"].iloc[0])
            guest_share = float(g_match["RevenueSharePct"].iloc[0])

    svc_cancel_val = 0.0
    if not ret_cat.empty:
        sc_match = ret_cat[ret_cat["ItemCategory"] == "Service & Adjustments"]
        if not sc_match.empty:
            svc_cancel_val = float(sc_match["CancelledValue"].iloc[0])
    svc_cancel_share = (
        svc_cancel_val / k["cancellation_value"] * 100.0
        if k["cancellation_value"] > 0
        else 0.0
    )

    wholesale_share = 0.0
    wholesale_cnt = 0
    if not rep_sum.empty:
        ws_match = rep_sum[rep_sum["CustomerSegment"].str.contains("Wholesale", na=False)]
        if not ws_match.empty:
            wholesale_share = float(ws_match["RevenueSharePct"].iloc[0])
            wholesale_cnt = int(ws_match["Customers"].iloc[0])

    insights = [
        (
            "Strong Q4 Seasonal Surge (Complete Months)",
            (
                f"Across complete calendar months, revenue climbed from a trough of {fmt_gbp(trough_m['Revenue'])} "
                f"in {trough_m['MonthYearLabel']} to a peak of {fmt_gbp(peak_m['Revenue'])} ({fmt_int(peak_m['Orders'])} orders) "
                f"in {peak_m['MonthYearLabel']} — a {peak_m['Revenue']/trough_m['Revenue']:.2f}x seasonal expansion."
                if peak_m is not None and trough_m is not None and trough_m["Revenue"] > 0
                else "Insufficient complete months in current filter to compare peak vs trough."
            ),
        ),
        (
            "Partial December 2011 Calendar Caveat",
            (
                f"December 2011 covers only Dec 1–9 ({fmt_gbp(m['partial_months']['Revenue'].iloc[0])} gross across "
                f"{fmt_int(m['partial_months']['Orders'].iloc[0])} orders) and must not be interpreted as a Q4 slowdown."
                if not m["partial_months"].empty
                else "No partial boundary months appear inside the active filter range."
            ),
        ),
        (
            "Merchandise Core vs Postage & Service Revenue",
            f"Physical merchandise drives {fmt_gbp(k['merchandise_revenue'])} ({fmt_pct(k['merchandise_revenue']/k['total_gross_revenue']*100 if k['total_gross_revenue'] else 0)}) of gross revenue, while postage/carriage and service adjustments add {fmt_gbp(k['postage_service_revenue'])}. Separating these prevents postage codes from skewing product rankings.",
        ),
        (
            "Broad Catalog with Clear Hero SKUs",
            (
                f"Out of {fmt_int(k['total_merchandise_products'])} merchandise SKUs, '{top1_prod['ProductName']}' leads revenue at "
                f"{fmt_gbp(top1_prod['Revenue'])} ({fmt_int(top1_prod['Orders'])} orders), while '{top1_qty['ProductName']}' leads unit volume ({fmt_int(top1_qty['Quantity'])} units)."
                if top1_prod is not None and top1_qty is not None
                else "No merchandise SKUs available under active filters."
            ),
        ),
        (
            "Heavy UK Reliance & Concentrated Export Hubs",
            (
                f"The UK accounts for {fmt_pct(k['domestic_share_pct'])} ({fmt_gbp(k['domestic_revenue'])}) of gross revenue. "
                f"Within the {fmt_gbp(k['international_revenue'])} international market, the top 3 export hubs "
                f"({', '.join(top3_intl['Country'].astype(str).tolist())}) generate {fmt_pct(top3_intl_share)} of all international revenue."
                if not top3_intl.empty
                else "Filter currently reflects single-market selection."
            ),
        ),
        (
            "Wholesale-Grade AOV in Key International Markets",
            (
                f"Several export markets exhibit multi-thousand-pound basket sizes—led by "
                f"{intl.iloc[0]['Country']} (AOV {fmt_gbp(intl.iloc[0]['AOV'], 2)})—indicating B2B/trade wholesaler purchasing rather than casual retail."
                if not intl.empty
                else "No international market records in current filter."
            ),
        ),
        (
            "Extreme Pareto & B2B Customer Concentration",
            f"Among {fmt_int(k['unique_customers'])} identified customers, the top 10% generate {fmt_pct(m['top_10_pct_customer_share'])} of identified revenue. High-frequency buyers (10+ orders, {fmt_int(wholesale_cnt)} accounts) drive {fmt_pct(wholesale_share)} of tracked customer spend.",
        ),
        (
            "Significant Unidentified / Guest Checkout Gap",
            f"Transactions missing a CustomerID contribute {fmt_gbp(guest_rev)} ({fmt_pct(guest_share)} of gross sales), obscuring true repeat retention and cross-sell attribution for nearly one-sixth of revenue.",
        ),
        (
            "Weekday Operations & Zero Saturday Dispatch",
            (
                f"{best_dow['DayOfWeek']} is the highest-revenue day ({fmt_gbp(best_dow['Revenue'])}, {fmt_pct(best_dow['RevenueSharePct'])}), "
                f"whereas Saturday records {fmt_int(sat_orders)} orders—confirming a weekday B2B/warehouse fulfillment cycle."
                if best_dow is not None
                else "No day-of-week data in active filter."
            ),
        ),
        (
            "Bulk Order Reversals & Non-Product Fee Leakage",
            f"Total C-prefixed cancellations equal {fmt_gbp(k['cancellation_value'])} ({fmt_pct(k['cancellation_rate_pct'], 2)} of gross sales), but {fmt_pct(svc_cancel_share)} ({fmt_gbp(svc_cancel_val)}) are service/marketplace fee reversals (e.g., Amazon fees and manual adjustments) alongside isolated mega-order cancellations.",
        ),
    ]

    render_section_header("Key Data-Backed Business Insights (10 Findings)")
    for i in range(0, len(insights), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j < len(insights):
                idx = i + j + 1
                title, body = insights[i + j]
                with cols[j]:
                    st.markdown(
                        f"""
                        <div class="insight-card">
                            <div class="insight-num">Insight {idx:02d}</div>
                            <div class="insight-title">{html.escape(title)}</div>
                            <div class="insight-body">{html.escape(body)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    recommendations = [
        ("High", "Inventory & Supply Chain", "Pre-Build Q4 Stock & Working Capital by August", "Scale safety stock for top seasonal and evergreen SKUs ahead of the Sep–Nov surge to avoid stockouts during peak demand."),
        ("High", "Wholesale Retention", "Launch Dedicated Key-Account Tier for Top 10% Buyers", "Assign account management, volume rebate tiers, and proactive reorder cadences to the high-frequency (10+ order) cohort driving over half of tracked customer revenue."),
        ("High", "Order & Risk Controls", "Enforce Credit/Deposit Verification on Mega-Orders", "Require staged authorization or confirmation deposits on unusually large single-SKU orders (e.g., >10,000 units) to eliminate massive same-month reversal spikes."),
        ("High", "Data & CRM Capture", "Eliminate Unidentified Checkout Gaps", "Mandate lightweight account IDs or trade-account tagging at checkout to capture the ~16.4% unidentified revenue stream for lifecycle CRM and cohort tracking."),
        ("Medium", "International Expansion", "Replicate NL/EIRE/DE Wholesale Playbook in Tier-2 EU & APAC", "Target distributors in Switzerland, Spain, Belgium, Sweden, and Japan where high AOV signals strong wholesale unit economics."),
        ("Medium", "Margin & Fee Governance", "Audit Marketplace Commissions & Manual Adjustments", "Track Amazon fees, bank charges, and manual credit adjustments on a dedicated P&L line separate from customer product returns."),
        ("Medium", "Fulfillment Operations", "Align Staffing & Carrier Pickups to Tue–Thu Peaks", "Concentrate warehouse picking capacity on Tuesday–Thursday peak windows and evaluate automated Sunday order batching or Saturday dispatch options."),
        ("Medium", "Merchandising & Basket Growth", "Bundle High-Velocity Low-Ticket SKUs with Core Giftware", "Pair high-unit-volume items (cake cases, bird ornaments, popcorn holders) with anchor giftware (cakestands, T-light holders) to lift One-Time buyer AOV and repeat rate."),
        ("Low", "Catalog Hygiene", "Standardize SKU Descriptions & Retire Zero-Price Ambiguity", "Enforce one canonical description per StockCode and require structured reason codes for inventory damage/write-off entries instead of free-text notes."),
        ("Low", "Financial Reporting", "Instrument Cost & Margin Tracking (COGS + Landed Freight)", "Integrate unit cost and shipping cost per SKU into ERP exports so future BI dashboards report Gross Margin (£ and %) alongside Gross Revenue."),
    ]

    render_section_header("Actionable Recommendations Roadmap (10 Actions)")
    rec_df = pd.DataFrame(
        recommendations,
        columns=["Priority", "Focus Area", "Recommended Action", "Expected Business Impact"],
    )
    st.dataframe(rec_df, width="stretch", hide_index=True)

    render_callout(
        "Dataset Limitations & Analytical Guardrails",
        "This dataset contains transaction price and quantity only—no product cost (COGS), gross margin, profit, marketing spend, or official product category taxonomy are available, so profit and margin are never fabricated. December 2011 is an incomplete 9-day month (Dec 1–9, 2011), and 135,080 raw rows lack a CustomerID.",
        tone="warning",
    )


def page_data_quality(
    sales_df: pd.DataFrame,
    returns_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    summary: CleaningSummary,
) -> None:
    render_section_header(
        "Data Quality, Cleaning Pipeline & Methodology",
        "Complete audit trail from 541,909 raw records in data.csv to validated analytical tables.",
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Raw Dataset Rows", fmt_int(summary.raw_rows), f"{summary.raw_columns} columns | Encoding: {summary.encoding_used}", ACCENT_SECONDARY)
    with c2:
        render_kpi_card("Exact Duplicates Removed", fmt_int(summary.exact_duplicates_removed), f"Remaining unique rows: {fmt_int(summary.deduped_rows)}", ACCENT_AMBER)
    with c3:
        render_kpi_card("Valid Positive Sales Rows", fmt_int(summary.positive_sales_rows), f"Gross Revenue: {fmt_gbp(summary.gross_sales_revenue)}", ACCENT_PRIMARY)
    with c4:
        render_kpi_card("Cancellations + Invalid Rows", fmt_int(summary.cancellation_rows + summary.total_invalid_rows), f"{fmt_int(summary.cancellation_rows)} C-invoices | {fmt_int(summary.total_invalid_rows)} invalid/adj", ACCENT_CORAL)

    pipeline_rows = [
        ("1. Raw CSV Ingestion", summary.raw_rows, f"Read with {summary.encoding_used} encoding to preserve £ symbols; parsed InvoiceDate (%m/%d/%Y %H:%M)."),
        ("2. Exact Duplicate Removal", -summary.exact_duplicates_removed, "Removed exact duplicates across all 8 raw columns (assumed duplicate export/logging)."),
        ("3. Deduplicated Base", summary.deduped_rows, "Clean unique transaction line items ready for partitioning."),
        ("4. Cancellations / Credit Notes", summary.cancellation_rows, "InvoiceNo starting with 'C', Quantity < 0, UnitPrice > 0. Isolated for returns & fee analysis."),
        ("5. Bad Debt Accounting Adjustments", summary.bad_debt_adjustment_rows, "InvoiceNo starting with 'A' (StockCode 'B', Adjust bad debt ±£11,062.06). Excluded from sales."),
        ("6. Non-C Negative Quantity Write-offs", summary.non_c_negative_qty_rows, "Quantity <= 0 without 'C' prefix (all UnitPrice = £0 inventory/damage adjustments). Excluded."),
        ("7. Zero / Non-Positive Price Positive Qty", summary.zero_or_neg_price_pos_qty_rows, "Quantity > 0 with UnitPrice <= 0 (unpriced/complimentary entries). Excluded."),
        ("8. Clean Positive Sales Dataset", summary.positive_sales_rows, "Retained transactions with missing CustomerID (132,185 rows) to preserve revenue completeness."),
    ]
    st.dataframe(
        pd.DataFrame(pipeline_rows, columns=["Pipeline Stage", "Row Count", "Rule & Assumption"]),
        width="stretch",
        hide_index=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        render_section_header("Raw Missing Values Audit")
        mv_df = pd.DataFrame(
            [
                {
                    "Column": col,
                    "Missing Count": cnt,
                    "Missing %": (cnt / summary.raw_rows) * 100.0,
                    "Handling Policy": (
                        "Retained for revenue KPIs; excluded only from CustomerID-level aggregations"
                        if col == "CustomerID"
                        else (
                            "Normalized; all valid positive sales rows have descriptions"
                            if col == "Description"
                            else "Zero missing values"
                        )
                    ),
                }
                for col, cnt in summary.missing_values_raw.items()
            ]
        )
        st.dataframe(
            mv_df,
            width="stretch",
            hide_index=True,
            column_config={
                "Missing Count": st.column_config.NumberColumn(format="%d"),
                "Missing %": st.column_config.NumberColumn(format="%.2f%%"),
            },
        )

    with col2:
        render_section_header("Merchandise vs Postage & Service Classification")
        cls_df = pd.DataFrame(
            [
                ("Merchandise", summary.merchandise_rows, summary.merchandise_revenue, "Standard product SKUs (5-digit codes, DCGS*, PADS)"),
                ("Postage & Carriage", summary.postage_carriage_rows, summary.postage_carriage_revenue, "StockCodes: POST, DOT (Dotcom Postage), C2 (Carriage)"),
                ("Service & Adjustments", summary.service_adjustment_rows, summary.service_adjustment_revenue, "StockCodes: M, D (Discount), S (Samples), BANK CHARGES, AMAZONFEE, CRUK, B"),
                ("Gift Voucher", summary.gift_voucher_rows, summary.gift_voucher_revenue, "StockCodes: GIFT_0001_*"),
            ],
            columns=["Item Category", "Positive Sales Rows", "Gross Revenue (£)", "Classification Rule"],
        )
        st.dataframe(
            cls_df,
            width="stretch",
            hide_index=True,
            column_config={
                "Positive Sales Rows": st.column_config.NumberColumn(format="%d"),
                "Gross Revenue (£)": st.column_config.NumberColumn(format="£%,.2f"),
            },
        )

    render_section_header("Sample Excluded / Invalid Records (Audit Preview)")
    if not invalid_df.empty:
        st.dataframe(
            invalid_df[
                ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "Country"]
            ].head(25),
            width="stretch",
            hide_index=True,
        )


# ---------------------------------------------------------------------------
# Main Application Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    inject_custom_css()

    if not DATA_PATH.exists():
        st.error(f"Dataset not found at {DATA_PATH}. Please ensure data.csv is in the project root.")
        st.stop()

    sales_df, returns_df, invalid_df, summary = load_cached_data(
        str(DATA_PATH), DATA_PATH.stat().st_mtime
    )
    min_date = sales_df["Date"].min()
    max_date = sales_df["Date"].max()
    init_filter_state(min_date, max_date)

    page, filters = render_sidebar(sales_df, min_date, max_date)

    filtered_sales = filter_transactions(sales_df, **filters)
    filtered_returns = filter_transactions(returns_df, **filters)
    render_export_sidebar(filtered_sales, filters)

    # Top Header Bar
    scope_label = "Merchandise Only" if filters["merchandise_only"] else "All Positive Sales"
    date_label = f"{filters['date_range'][0].strftime('%d %b %Y')} – {filters['date_range'][1].strftime('%d %b %Y')}"
    st.markdown(
        f"""
        <div class="bi-header">
            <div>
                <div class="bi-header-title">Online Retail — Business Sales Performance Analytics</div>
                <div class="bi-header-subtitle">{html.escape(page)} · Interactive BI Dashboard powered by real dataset calculations</div>
            </div>
            <div class="bi-badge-row">
                <span class="bi-badge">{html.escape(date_label)}</span>
                <span class="bi-badge bi-badge-secondary">{len(filtered_sales):,} Sales Rows</span>
                <span class="bi-badge bi-badge-amber">{html.escape(scope_label)}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Graceful empty-state handling (Data Quality & Methodology remains viewable even if filters are empty)
    if filtered_sales.empty and page != "Data Quality and Methodology":
        render_empty_state(min_date, max_date, len(filtered_returns))
        return

    kpis = compute_kpis(filtered_sales, filtered_returns)

    if page == "Executive Overview":
        page_executive_overview(filtered_sales, filtered_returns, kpis, summary)
    elif page == "Sales and Revenue Analysis":
        page_sales_and_revenue(filtered_sales, filtered_returns)
    elif page == "Product Performance":
        page_product_performance(filtered_sales)
    elif page == "Geographic Analysis":
        page_geographic_analysis(filtered_sales)
    elif page == "Customer Analysis":
        page_customer_analysis(filtered_sales, kpis)
    elif page == "Returns and Cancellations":
        page_returns_and_cancellations(filtered_sales, filtered_returns, kpis)
    elif page == "Business Insights and Recommendations":
        page_business_insights(filtered_sales, filtered_returns, summary)
    elif page == "Data Quality and Methodology":
        page_data_quality(sales_df, returns_df, invalid_df, summary)


if __name__ == "__main__":
    main()
