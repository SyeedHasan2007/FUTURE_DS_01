"""Unit and integration tests for data cleaning, KPIs, filters, and edge cases."""

from __future__ import annotations

from pathlib import Path
import datetime as dt

import pandas as pd
import pytest

from analysis import (
    compute_kpis,
    country_performance,
    customer_behavior,
    filter_transactions,
    market_distribution,
    monthly_performance,
    returns_analysis,
    revenue_by_day_of_week,
    top_products,
)
from data_cleaning import clean_retail_data

ROOT_DIR = Path(__file__).resolve().parent.parent
REAL_CSV = ROOT_DIR / "data.csv"


@pytest.fixture()
def synthetic_csv(tmp_path: Path) -> Path:
    """Create a small cp1252 CSV covering duplicates, cancellations, fees, guest rows, and partial month."""
    rows = [
        "InvoiceNo,StockCode,Description,Quantity,InvoiceDate,UnitPrice,CustomerID,Country",
        # Valid UK merch sale (x2 duplicate -> keep 1)
        "500001,85123A,WHITE LANTERN,2,10/5/2011 10:00,5.00,10001,United Kingdom",
        "500001,85123A,WHITE LANTERN,2,10/5/2011 10:00,5.00,10001,United Kingdom",
        # Valid UK postage on same invoice
        "500001,POST,POSTAGE,1,10/5/2011 10:00,15.00,10001,United Kingdom",
        # Valid International guest order (missing CustomerID) in Nov 2011
        "500002,22423,CAKESTAND,3,11/12/2011 14:30,10.00,,Germany",
        # Valid Gift voucher with £ byte in cp1252 in partial Dec 2011
        "500003,gift_0001_10,Gift Voucher £10.00,1,12/4/2011 09:15,10.00,10002,United Kingdom",
        # Cancellation C-invoice
        "C500004,85123A,WHITE LANTERN,-1,11/15/2011 11:00,5.00,10001,United Kingdom",
        # Bad debt adjustment A-invoice
        "A500005,B,Adjust bad debt,1,11/20/2011 12:00,-50.00,,United Kingdom",
        # Non-C negative quantity zero-price write-off
        "500006,85123A,damages,-5,11/21/2011 15:00,0.00,,United Kingdom",
        # Zero-price positive quantity item
        "500007,85123A,,2,11/22/2011 16:00,0.00,,United Kingdom",
    ]
    csv_file = tmp_path / "sample.csv"
    csv_file.write_bytes("\n".join(rows).encode("cp1252"))
    return csv_file


def test_cleaning_rules_and_partitioning(synthetic_csv: Path) -> None:
    cleaned = clean_retail_data(synthetic_csv)
    s = cleaned.summary

    assert s.raw_rows == 9
    assert s.exact_duplicates_removed == 1
    assert s.deduped_rows == 8
    assert s.positive_sales_rows == 4
    assert s.cancellation_rows == 1
    assert s.total_invalid_rows == 3
    assert s.bad_debt_adjustment_rows == 1
    assert s.non_c_negative_qty_rows == 1
    assert s.zero_or_neg_price_pos_qty_rows == 1
    assert s.positive_sales_missing_customer_id == 1

    # Revenue check: (2*5) + (1*15) + (3*10) + (1*10) = 65.0
    assert pytest.approx(s.gross_sales_revenue, rel=1e-6) == 65.0
    assert pytest.approx(s.merchandise_revenue, rel=1e-6) == 40.0
    assert pytest.approx(s.postage_carriage_revenue, rel=1e-6) == 15.0
    assert pytest.approx(s.gift_voucher_revenue, rel=1e-6) == 10.0
    assert pytest.approx(s.cancellation_value, rel=1e-6) == 5.0
    assert "2011-12" in s.partial_months


def test_kpis_filters_and_empty_handling(synthetic_csv: Path) -> None:
    cleaned = clean_retail_data(synthetic_csv)
    kpis = compute_kpis(cleaned.sales_df, cleaned.returns_df)

    assert kpis["total_orders"] == 3
    assert kpis["total_quantity_sold"] == 7
    assert kpis["unique_customers"] == 2
    assert kpis["total_countries"] == 2
    assert kpis["total_products"] == 4
    assert pytest.approx(kpis["average_order_value"], rel=1e-6) == 65.0 / 3.0
    assert pytest.approx(kpis["domestic_revenue"], rel=1e-6) == 35.0
    assert pytest.approx(kpis["international_revenue"], rel=1e-6) == 30.0
    # Oct (25) -> Nov (30): +20% MoM; Dec is partial so excluded from MoM
    assert pytest.approx(kpis["latest_complete_mom_pct"], rel=1e-6) == 20.0

    # Merchandise filter check
    merch_only = filter_transactions(cleaned.sales_df, merchandise_only=True)
    assert len(merch_only) == 2
    top_m = top_products(cleaned.sales_df, metric="Revenue", n=10, merchandise_only=True)
    assert list(top_m["StockCodeNormalized"]) == ["22423", "85123A"]

    # Empty filter result must not crash any aggregation
    empty_sales = filter_transactions(
        cleaned.sales_df, date_range=(dt.date(2020, 1, 1), dt.date(2020, 1, 2))
    )
    empty_returns = filter_transactions(
        cleaned.returns_df, date_range=(dt.date(2020, 1, 1), dt.date(2020, 1, 2))
    )
    assert empty_sales.empty
    empty_kpis = compute_kpis(empty_sales, empty_returns)
    assert empty_kpis["total_gross_revenue"] == 0.0
    assert empty_kpis["total_orders"] == 0
    assert monthly_performance(empty_sales, empty_returns).empty
    assert top_products(empty_sales).empty
    assert country_performance(empty_sales).empty
    assert market_distribution(empty_sales).empty
    assert revenue_by_day_of_week(empty_sales).empty
    assert customer_behavior(empty_sales)["customer_df"].empty
    assert returns_analysis(empty_sales, empty_returns)["by_category"].empty


@pytest.mark.skipif(not REAL_CSV.exists(), reason="data.csv not present")
def test_real_dataset_kpi_conservation_and_integrity() -> None:
    cleaned = clean_retail_data(REAL_CSV)
    s = cleaned.summary

    # Row conservation
    assert s.raw_rows - s.exact_duplicates_removed == s.deduped_rows
    assert (
        s.positive_sales_rows + s.cancellation_rows + s.total_invalid_rows
        == s.deduped_rows
    )

    kpis = compute_kpis(cleaned.sales_df, cleaned.returns_df)

    # Market & category revenue additivity
    assert pytest.approx(
        kpis["domestic_revenue"] + kpis["international_revenue"], rel=1e-9
    ) == kpis["total_gross_revenue"]
    assert pytest.approx(
        kpis["merchandise_revenue"] + kpis["postage_service_revenue"], rel=1e-9
    ) == kpis["total_gross_revenue"]
    assert pytest.approx(
        kpis["total_gross_revenue"] - kpis["cancellation_value"], rel=1e-9
    ) == kpis["net_revenue"]

    # Partial month guard
    assert "2011-12" in s.partial_months
    monthly = monthly_performance(cleaned.sales_df, cleaned.returns_df)
    dec_row = monthly[monthly["MonthYear"] == "2011-12"].iloc[0]
    assert bool(dec_row["IsPartialMonth"]) is True
    assert pd.isna(dec_row["MoM_Growth_Pct"])

    # Independent cross-check of positive sales count & customer count
    assert len(cleaned.sales_df) == 524877
    assert kpis["unique_customers"] == 4338
    assert kpis["total_countries"] == 38


@pytest.mark.skipif(not REAL_CSV.exists(), reason="data.csv not present")
def test_streamlit_app_all_pages_and_filters() -> None:
    """Validate all 8 dashboard pages, filters, empty-state handling, and reset via AppTest."""
    from streamlit.testing.v1 import AppTest

    pages = [
        "Executive Overview",
        "Sales and Revenue Analysis",
        "Product Performance",
        "Geographic Analysis",
        "Customer Analysis",
        "Returns and Cancellations",
        "Business Insights and Recommendations",
        "Data Quality and Methodology",
    ]

    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=60)
    at.run()
    assert not at.exception, f"Initial app exception: {at.exception}"

    for page in pages:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f"Exception on page '{page}': {at.exception}"

    # Toggle postage/service inclusion on Product Performance
    at.sidebar.radio[0].set_value("Product Performance").run()
    at.toggle[0].set_value(True).run()
    assert not at.exception
    at.toggle[0].set_value(False).run()
    assert not at.exception

    # Filter to International market on Executive Overview
    at.sidebar.radio[0].set_value("Executive Overview").run()
    at.sidebar.multiselect[2].set_value(["International"]).run()
    assert not at.exception

    # Trigger empty state (Year 2010 + Month June) across multiple pages
    at.sidebar.multiselect[0].set_value([2010]).run()
    at.sidebar.multiselect[1].set_value([6]).run()
    assert not at.exception
    assert any("No Positive Sales Match" in m.value for m in at.markdown)

    # Reset filters via sidebar button
    reset_btns = [b for b in at.sidebar.button if "Reset" in b.label]
    assert len(reset_btns) == 1
    reset_btns[0].click().run()
    assert not at.exception
    assert not any("No Positive Sales Match" in m.value for m in at.markdown)

