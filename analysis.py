"""Business intelligence calculations, aggregations, filtering, and KPI analytics."""

from __future__ import annotations

from typing import Any, Iterable
import datetime as dt

import numpy as np
import pandas as pd

from data_cleaning import CleaningSummary, DAY_ORDER


def filter_transactions(
    df: pd.DataFrame,
    date_range: tuple[dt.date, dt.date] | None = None,
    years: Iterable[int] | None = None,
    months: Iterable[int] | None = None,
    countries: Iterable[str] | None = None,
    markets: Iterable[str] | None = None,
    products: Iterable[str] | None = None,
    merchandise_only: bool = False,
) -> pd.DataFrame:
    """Apply interactive dashboard filters consistently to sales or returns DataFrames."""
    if df.empty:
        return df

    mask = pd.Series(True, index=df.index)

    if date_range is not None and len(date_range) == 2:
        start_date, end_date = date_range
        if start_date is not None:
            mask &= df["Date"] >= start_date
        if end_date is not None:
            mask &= df["Date"] <= end_date

    if years:
        mask &= df["Year"].isin(list(years))

    if months:
        mask &= df["Month"].isin(list(months))

    if countries:
        mask &= df["Country"].isin(list(countries))

    if markets:
        mask &= df["Market"].isin(list(markets))

    if products:
        mask &= df["ProductName"].isin(list(products))

    if merchandise_only:
        mask &= df["IsMerchandise"]

    return df.loc[mask]


def compute_kpis(sales_df: pd.DataFrame, returns_df: pd.DataFrame) -> dict[str, Any]:
    """Compute core business KPIs dynamically from filtered sales and returns DataFrames."""
    if sales_df.empty:
        cancel_val = float(returns_df["Revenue"].abs().sum()) if not returns_df.empty else 0.0
        cancel_orders = int(returns_df["InvoiceNo"].nunique()) if not returns_df.empty else 0
        return {
            "total_gross_revenue": 0.0,
            "merchandise_revenue": 0.0,
            "postage_service_revenue": 0.0,
            "total_orders": 0,
            "total_quantity_sold": 0,
            "unique_customers": 0,
            "identified_revenue": 0.0,
            "identified_revenue_share_pct": 0.0,
            "average_order_value": 0.0,
            "total_countries": 0,
            "total_products": 0,
            "total_merchandise_products": 0,
            "latest_complete_mom_pct": None,
            "latest_complete_month": None,
            "avg_complete_mom_pct": None,
            "domestic_revenue": 0.0,
            "international_revenue": 0.0,
            "domestic_share_pct": 0.0,
            "international_share_pct": 0.0,
            "cancellation_value": cancel_val,
            "cancellation_orders": cancel_orders,
            "cancellation_rate_pct": 0.0,
            "net_revenue": -cancel_val,
        }

    total_gross_revenue = float(sales_df["Revenue"].sum())
    merchandise_revenue = float(sales_df.loc[sales_df["IsMerchandise"], "Revenue"].sum())
    postage_service_revenue = total_gross_revenue - merchandise_revenue
    total_orders = int(sales_df["InvoiceNo"].nunique())
    total_quantity_sold = int(sales_df["Quantity"].sum())

    ident_mask = sales_df["HasCustomerID"]
    unique_customers = int(sales_df.loc[ident_mask, "CustomerID"].nunique())
    identified_revenue = float(sales_df.loc[ident_mask, "Revenue"].sum())
    identified_revenue_share_pct = (
        (identified_revenue / total_gross_revenue) * 100.0 if total_gross_revenue > 0 else 0.0
    )

    average_order_value = total_gross_revenue / total_orders if total_orders > 0 else 0.0
    total_countries = int(sales_df["Country"].nunique())
    total_products = int(sales_df["StockCodeNormalized"].nunique())
    total_merchandise_products = int(
        sales_df.loc[sales_df["IsMerchandise"], "StockCodeNormalized"].nunique()
    )

    dom_rev = float(sales_df.loc[sales_df["Market"] == "Domestic (UK)", "Revenue"].sum())
    intl_rev = float(sales_df.loc[sales_df["Market"] == "International", "Revenue"].sum())
    dom_share = (dom_rev / total_gross_revenue) * 100.0 if total_gross_revenue > 0 else 0.0
    intl_share = (intl_rev / total_gross_revenue) * 100.0 if total_gross_revenue > 0 else 0.0

    # Monthly growth across complete months
    monthly = monthly_performance(sales_df, returns_df)
    complete_monthly = monthly[~monthly["IsPartialMonth"]].dropna(subset=["MoM_Growth_Pct"])
    if not complete_monthly.empty:
        latest_complete_mom_pct = float(complete_monthly.iloc[-1]["MoM_Growth_Pct"])
        latest_complete_month = str(complete_monthly.iloc[-1]["MonthYearLabel"])
        avg_complete_mom_pct = float(complete_monthly["MoM_Growth_Pct"].mean())
    else:
        latest_complete_mom_pct = None
        latest_complete_month = None
        avg_complete_mom_pct = None

    cancel_val = float(returns_df["Revenue"].abs().sum()) if not returns_df.empty else 0.0
    cancel_orders = int(returns_df["InvoiceNo"].nunique()) if not returns_df.empty else 0
    cancel_rate = (cancel_val / total_gross_revenue) * 100.0 if total_gross_revenue > 0 else 0.0

    return {
        "total_gross_revenue": total_gross_revenue,
        "merchandise_revenue": merchandise_revenue,
        "postage_service_revenue": postage_service_revenue,
        "total_orders": total_orders,
        "total_quantity_sold": total_quantity_sold,
        "unique_customers": unique_customers,
        "identified_revenue": identified_revenue,
        "identified_revenue_share_pct": identified_revenue_share_pct,
        "average_order_value": average_order_value,
        "total_countries": total_countries,
        "total_products": total_products,
        "total_merchandise_products": total_merchandise_products,
        "latest_complete_mom_pct": latest_complete_mom_pct,
        "latest_complete_month": latest_complete_month,
        "avg_complete_mom_pct": avg_complete_mom_pct,
        "domestic_revenue": dom_rev,
        "international_revenue": intl_rev,
        "domestic_share_pct": dom_share,
        "international_share_pct": intl_share,
        "cancellation_value": cancel_val,
        "cancellation_orders": cancel_orders,
        "cancellation_rate_pct": cancel_rate,
        "net_revenue": total_gross_revenue - cancel_val,
    }


def monthly_performance(
    sales_df: pd.DataFrame, returns_df: pd.DataFrame | None = None
) -> pd.DataFrame:
    """Aggregate monthly revenue, orders, AOV, MoM growth, and cancellations."""
    cols = [
        "MonthYear",
        "MonthYearLabel",
        "Revenue",
        "MerchandiseRevenue",
        "Orders",
        "Quantity",
        "Customers",
        "AOV",
        "MoM_Growth_Pct",
        "IsPartialMonth",
        "CancellationValue",
        "CancellationOrders",
        "CancellationRatePct",
        "NetRevenue",
    ]
    if sales_df.empty:
        return pd.DataFrame(columns=cols)

    grouped = (
        sales_df.groupby(["MonthYear", "MonthYearLabel"], observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Quantity=("Quantity", "sum"),
            Customers=("CustomerID", "nunique"),
            IsPartialMonth=("IsPartialMonth", "any"),
        )
        .reset_index()
        .sort_values("MonthYear")
        .reset_index(drop=True)
    )

    merch = (
        sales_df[sales_df["IsMerchandise"]]
        .groupby("MonthYear", observed=True)["Revenue"]
        .sum()
        .rename("MerchandiseRevenue")
    )
    grouped = grouped.merge(merch, on="MonthYear", how="left")
    grouped["MerchandiseRevenue"] = grouped["MerchandiseRevenue"].fillna(0.0)
    grouped["AOV"] = np.where(
        grouped["Orders"] > 0, grouped["Revenue"] / grouped["Orders"], 0.0
    )

    if returns_df is not None and not returns_df.empty:
        ret_grouped = (
            returns_df.assign(AbsRev=returns_df["Revenue"].abs())
            .groupby("MonthYear", observed=True)
            .agg(
                CancellationValue=("AbsRev", "sum"),
                CancellationOrders=("InvoiceNo", "nunique"),
            )
            .reset_index()
        )
        grouped = grouped.merge(ret_grouped, on="MonthYear", how="left")
        grouped["CancellationValue"] = grouped["CancellationValue"].fillna(0.0)
        grouped["CancellationOrders"] = grouped["CancellationOrders"].fillna(0).astype(int)
    else:
        grouped["CancellationValue"] = 0.0
        grouped["CancellationOrders"] = 0

    grouped["CancellationRatePct"] = np.where(
        grouped["Revenue"] > 0,
        (grouped["CancellationValue"] / grouped["Revenue"]) * 100.0,
        0.0,
    )
    grouped["NetRevenue"] = grouped["Revenue"] - grouped["CancellationValue"]

    # Compute MoM growth; suppress misleading MoM comparison when target month is partial
    grouped["MoM_Growth_Pct"] = grouped["Revenue"].pct_change() * 100.0
    grouped.loc[grouped["IsPartialMonth"], "MoM_Growth_Pct"] = np.nan

    grouped["MonthDisplay"] = np.where(
        grouped["IsPartialMonth"],
        grouped["MonthYearLabel"].astype(str) + " (Partial)",
        grouped["MonthYearLabel"].astype(str),
    )
    return grouped


def top_products(
    sales_df: pd.DataFrame,
    metric: str = "Revenue",
    n: int = 10,
    merchandise_only: bool = True,
) -> pd.DataFrame:
    """Return top N products ranked by Revenue or Quantity."""
    cols = [
        "StockCodeNormalized",
        "ProductName",
        "ItemCategory",
        "Revenue",
        "Quantity",
        "Orders",
        "AvgUnitPrice",
        "RevenueSharePct",
    ]
    if sales_df.empty:
        return pd.DataFrame(columns=cols)

    subset = sales_df[sales_df["IsMerchandise"]] if merchandise_only else sales_df
    if subset.empty:
        return pd.DataFrame(columns=cols)

    total_rev = float(subset["Revenue"].sum())
    agg = (
        subset.groupby(["StockCodeNormalized", "ProductName", "ItemCategory"], observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            Quantity=("Quantity", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
        .reset_index()
    )
    agg["AvgUnitPrice"] = np.where(
        agg["Quantity"] > 0, agg["Revenue"] / agg["Quantity"], 0.0
    )
    agg["RevenueSharePct"] = np.where(
        total_rev > 0, (agg["Revenue"] / total_rev) * 100.0, 0.0
    )
    sort_col = "Quantity" if metric == "Quantity" else "Revenue"
    return agg.sort_values(sort_col, ascending=False).head(n).reset_index(drop=True)


def item_category_breakdown(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Break down revenue and line items by Merchandise vs Postage/Service/Vouchers."""
    if sales_df.empty:
        return pd.DataFrame(
            columns=["ItemCategory", "Revenue", "LineItems", "Quantity", "Orders", "RevenueSharePct"]
        )
    total_rev = float(sales_df["Revenue"].sum())
    agg = (
        sales_df.groupby("ItemCategory", observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            LineItems=("InvoiceNo", "size"),
            Quantity=("Quantity", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
        .reset_index(drop=True)
    )
    agg["RevenueSharePct"] = np.where(
        total_rev > 0, (agg["Revenue"] / total_rev) * 100.0, 0.0
    )
    return agg


def country_performance(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate sales performance across all countries."""
    cols = [
        "Country",
        "Market",
        "Revenue",
        "Orders",
        "Quantity",
        "Customers",
        "AOV",
        "RevenueSharePct",
    ]
    if sales_df.empty:
        return pd.DataFrame(columns=cols)

    total_rev = float(sales_df["Revenue"].sum())
    agg = (
        sales_df.groupby(["Country", "Market"], observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Quantity=("Quantity", "sum"),
            Customers=("CustomerID", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
        .reset_index(drop=True)
    )
    agg["AOV"] = np.where(agg["Orders"] > 0, agg["Revenue"] / agg["Orders"], 0.0)
    agg["RevenueSharePct"] = np.where(
        total_rev > 0, (agg["Revenue"] / total_rev) * 100.0, 0.0
    )
    return agg


def market_distribution(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Domestic (UK) vs International market share."""
    if sales_df.empty:
        return pd.DataFrame(
            columns=["Market", "Revenue", "Orders", "Quantity", "Customers", "AOV", "RevenueSharePct"]
        )
    total_rev = float(sales_df["Revenue"].sum())
    agg = (
        sales_df.groupby("Market", observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Quantity=("Quantity", "sum"),
            Customers=("CustomerID", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
        .reset_index(drop=True)
    )
    agg["AOV"] = np.where(agg["Orders"] > 0, agg["Revenue"] / agg["Orders"], 0.0)
    agg["RevenueSharePct"] = np.where(
        total_rev > 0, (agg["Revenue"] / total_rev) * 100.0, 0.0
    )
    return agg


def top_international_markets(sales_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return top N international (non-UK) markets by revenue."""
    intl = sales_df[sales_df["Market"] == "International"]
    return country_performance(intl).head(n).reset_index(drop=True)


def customer_behavior(sales_df: pd.DataFrame) -> dict[str, Any]:
    """Compute customer-level RFM-like purchase metrics and guest vs identified split."""
    empty_cust = pd.DataFrame(
        columns=[
            "CustomerID",
            "Revenue",
            "Orders",
            "Quantity",
            "DistinctProducts",
            "AOV",
            "FirstPurchase",
            "LastPurchase",
            "RecencyDays",
            "Segment",
        ]
    )
    if sales_df.empty:
        return {
            "customer_df": empty_cust,
            "identified_vs_guest": pd.DataFrame(
                columns=["CustomerType", "Revenue", "Orders", "LineItems", "RevenueSharePct"]
            ),
            "repeat_summary": pd.DataFrame(
                columns=["CustomerSegment", "Customers", "Revenue", "Orders", "RevenueSharePct"]
            ),
            "frequency_buckets": pd.DataFrame(
                columns=["OrderFrequencyBucket", "Customers", "Revenue"]
            ),
            "top_customers": empty_cust,
        }

    total_rev = float(sales_df["Revenue"].sum())
    id_split = (
        sales_df.assign(
            CustomerType=np.where(
                sales_df["HasCustomerID"], "Identified Customers", "Unidentified / Guest"
            )
        )
        .groupby("CustomerType", observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            LineItems=("InvoiceNo", "size"),
        )
        .reset_index()
    )
    id_split["RevenueSharePct"] = np.where(
        total_rev > 0, (id_split["Revenue"] / total_rev) * 100.0, 0.0
    )

    ident_df = sales_df[sales_df["HasCustomerID"]]
    if ident_df.empty:
        return {
            "customer_df": empty_cust,
            "identified_vs_guest": id_split,
            "repeat_summary": pd.DataFrame(
                columns=["CustomerSegment", "Customers", "Revenue", "Orders", "RevenueSharePct"]
            ),
            "frequency_buckets": pd.DataFrame(
                columns=["OrderFrequencyBucket", "Customers", "Revenue"]
            ),
            "top_customers": empty_cust,
        }

    ref_date = ident_df["InvoiceDate"].max()
    cust_df = (
        ident_df.groupby("CustomerID", observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Quantity=("Quantity", "sum"),
            DistinctProducts=("StockCodeNormalized", "nunique"),
            FirstPurchase=("InvoiceDate", "min"),
            LastPurchase=("InvoiceDate", "max"),
        )
        .reset_index()
    )
    cust_df["AOV"] = np.where(
        cust_df["Orders"] > 0, cust_df["Revenue"] / cust_df["Orders"], 0.0
    )
    cust_df["RecencyDays"] = (ref_date - cust_df["LastPurchase"]).dt.days

    cust_df["Segment"] = np.where(
        cust_df["Orders"] >= 10,
        "Wholesale / High-Frequency (10+ Orders)",
        np.where(
            cust_df["Orders"] >= 2,
            "Repeat Buyers (2-9 Orders)",
            "One-Time Buyers (1 Order)",
        ),
    )

    ident_rev = float(cust_df["Revenue"].sum())
    repeat_summary = (
        cust_df.groupby("Segment", observed=True)
        .agg(
            Customers=("CustomerID", "count"),
            Revenue=("Revenue", "sum"),
            Orders=("Orders", "sum"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
        .reset_index(drop=True)
    )
    repeat_summary["CustomerSegment"] = repeat_summary["Segment"]
    repeat_summary["RevenueSharePct"] = np.where(
        ident_rev > 0, (repeat_summary["Revenue"] / ident_rev) * 100.0, 0.0
    )

    bins = [0, 1, 2, 5, 10, 25, 10_000]
    labels = ["1 Order", "2 Orders", "3-5 Orders", "6-10 Orders", "11-25 Orders", "26+ Orders"]
    cust_df["OrderFrequencyBucket"] = pd.cut(
        cust_df["Orders"], bins=bins, labels=labels, right=True
    )
    freq_buckets = (
        cust_df.groupby("OrderFrequencyBucket", observed=False)
        .agg(Customers=("CustomerID", "count"), Revenue=("Revenue", "sum"))
        .reset_index()
    )

    top_cust = cust_df.sort_values("Revenue", ascending=False).head(15).reset_index(drop=True)

    return {
        "customer_df": cust_df,
        "identified_vs_guest": id_split,
        "repeat_summary": repeat_summary,
        "frequency_buckets": freq_buckets,
        "top_customers": top_cust,
    }


def revenue_by_day_of_week(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue, orders, and AOV by day of week (Monday through Sunday)."""
    if sales_df.empty:
        return pd.DataFrame(
            columns=["DayOfWeek", "Revenue", "Orders", "Quantity", "AOV", "RevenueSharePct"]
        )
    total_rev = float(sales_df["Revenue"].sum())
    agg = (
        sales_df.groupby("DayOfWeek", observed=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Quantity=("Quantity", "sum"),
        )
        .reset_index()
    )
    agg["DayOfWeek"] = pd.Categorical(agg["DayOfWeek"], categories=DAY_ORDER, ordered=True)
    agg = agg.sort_values("DayOfWeek").reset_index(drop=True)
    agg["AOV"] = np.where(agg["Orders"] > 0, agg["Revenue"] / agg["Orders"], 0.0)
    agg["RevenueSharePct"] = np.where(
        total_rev > 0, (agg["Revenue"] / total_rev) * 100.0, 0.0
    )
    return agg


def revenue_by_hour(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue and order volume by hour of day (0-23)."""
    if sales_df.empty:
        return pd.DataFrame(columns=["Hour", "Revenue", "Orders"])
    return (
        sales_df.groupby("Hour", observed=True)
        .agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"))
        .reset_index()
        .sort_values("Hour")
        .reset_index(drop=True)
    )


def returns_analysis(sales_df: pd.DataFrame, returns_df: pd.DataFrame) -> dict[str, Any]:
    """Analyze cancellation trends, top cancelled items, and country-level return rates."""
    if returns_df.empty:
        return {
            "by_category": pd.DataFrame(
                columns=["ItemCategory", "CancelledValue", "CancelledUnits", "CancelledOrders"]
            ),
            "top_cancelled_products": pd.DataFrame(
                columns=["StockCodeNormalized", "ProductName", "ItemCategory", "CancelledValue", "CancelledUnits", "CancelledOrders"]
            ),
            "by_country": pd.DataFrame(
                columns=["Country", "CancelledValue", "GrossRevenue", "CancellationRatePct", "CancelledOrders"]
            ),
        }

    ret = returns_df.assign(
        AbsRev=returns_df["Revenue"].abs(),
        AbsQty=returns_df["Quantity"].abs(),
    )

    by_category = (
        ret.groupby("ItemCategory", observed=True)
        .agg(
            CancelledValue=("AbsRev", "sum"),
            CancelledUnits=("AbsQty", "sum"),
            CancelledOrders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("CancelledValue", ascending=False)
        .reset_index(drop=True)
    )

    top_cancelled_products = (
        ret.groupby(["StockCodeNormalized", "ProductName", "ItemCategory"], observed=True)
        .agg(
            CancelledValue=("AbsRev", "sum"),
            CancelledUnits=("AbsQty", "sum"),
            CancelledOrders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("CancelledValue", ascending=False)
        .head(15)
        .reset_index(drop=True)
    )

    ret_country = (
        ret.groupby("Country", observed=True)
        .agg(
            CancelledValue=("AbsRev", "sum"),
            CancelledOrders=("InvoiceNo", "nunique"),
        )
        .reset_index()
    )
    if not sales_df.empty:
        sales_country = (
            sales_df.groupby("Country", observed=True)["Revenue"]
            .sum()
            .rename("GrossRevenue")
            .reset_index()
        )
        by_country = ret_country.merge(sales_country, on="Country", how="left")
        by_country["GrossRevenue"] = by_country["GrossRevenue"].fillna(0.0)
    else:
        by_country = ret_country.copy()
        by_country["GrossRevenue"] = 0.0

    by_country["CancellationRatePct"] = np.where(
        by_country["GrossRevenue"] > 0,
        (by_country["CancelledValue"] / by_country["GrossRevenue"]) * 100.0,
        0.0,
    )
    by_country = by_country.sort_values("CancelledValue", ascending=False).reset_index(drop=True)

    return {
        "by_category": by_category,
        "top_cancelled_products": top_cancelled_products,
        "by_country": by_country,
    }


def compute_full_report_metrics(
    sales_df: pd.DataFrame,
    returns_df: pd.DataFrame,
    summary: CleaningSummary,
) -> dict[str, Any]:
    """Compute full structured metrics for the Business Insights page and markdown reports."""
    kpis = compute_kpis(sales_df, returns_df)
    monthly = monthly_performance(sales_df, returns_df)
    complete_months = monthly[~monthly["IsPartialMonth"]].copy()
    partial_months = monthly[monthly["IsPartialMonth"]].copy()

    top_prod_rev = top_products(sales_df, metric="Revenue", n=10, merchandise_only=True)
    top_prod_qty = top_products(sales_df, metric="Quantity", n=10, merchandise_only=True)
    cat_breakdown = item_category_breakdown(sales_df)
    countries = country_performance(sales_df)
    intl_top = top_international_markets(sales_df, n=10)
    cust = customer_behavior(sales_df)
    dow = revenue_by_day_of_week(sales_df)
    hourly = revenue_by_hour(sales_df)
    ret = returns_analysis(sales_df, returns_df)

    # Top 10% customer concentration
    cdf = cust["customer_df"]
    top_10_pct_rev_share = 0.0
    median_cust_rev = 0.0
    median_cust_orders = 0.0
    if not cdf.empty:
        n_top = max(1, int(np.ceil(len(cdf) * 0.10)))
        top_10_pct_rev_share = (
            float(cdf.sort_values("Revenue", ascending=False).head(n_top)["Revenue"].sum())
            / float(cdf["Revenue"].sum())
            * 100.0
        )
        median_cust_rev = float(cdf["Revenue"].median())
        median_cust_orders = float(cdf["Orders"].median())

    return {
        "summary": summary,
        "kpis": kpis,
        "monthly": monthly,
        "complete_months": complete_months,
        "partial_months": partial_months,
        "top_prod_rev": top_prod_rev,
        "top_prod_qty": top_prod_qty,
        "cat_breakdown": cat_breakdown,
        "countries": countries,
        "intl_top": intl_top,
        "customer_metrics": cust,
        "top_10_pct_customer_share": top_10_pct_rev_share,
        "median_customer_revenue": median_cust_rev,
        "median_customer_orders": median_cust_orders,
        "dow": dow,
        "hourly": hourly,
        "returns": ret,
    }
