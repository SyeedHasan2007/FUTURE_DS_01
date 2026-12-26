"""Data loading, cleaning, validation, and feature engineering for Online Retail."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import calendar

import numpy as np
import pandas as pd

POSTAGE_STOCK_CODES = frozenset({"POST", "DOT", "C2"})
SERVICE_STOCK_CODES = frozenset(
    {"M", "D", "S", "BANK CHARGES", "AMAZONFEE", "CRUK", "B"}
)

DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


@dataclass
class CleaningSummary:
    """Audit metrics documenting every stage of dataset cleaning."""

    raw_rows: int
    raw_columns: int
    encoding_used: str
    missing_values_raw: dict[str, int]
    exact_duplicates_removed: int
    deduped_rows: int
    invalid_date_rows: int
    cancellation_rows: int
    bad_debt_adjustment_rows: int
    non_c_negative_qty_rows: int
    zero_or_neg_price_pos_qty_rows: int
    total_invalid_rows: int
    positive_sales_rows: int
    positive_sales_missing_customer_id: int
    positive_sales_with_customer_id: int
    merchandise_rows: int
    postage_carriage_rows: int
    service_adjustment_rows: int
    gift_voucher_rows: int
    date_min: str
    date_max: str
    partial_months: list[str]
    gross_sales_revenue: float
    merchandise_revenue: float
    postage_carriage_revenue: float
    service_adjustment_revenue: float
    gift_voucher_revenue: float
    cancellation_value: float
    net_revenue_after_cancellations: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CleanedRetailData:
    """Container for cleaned positive sales, cancellations, invalid rows, and audit summary."""

    sales_df: pd.DataFrame
    returns_df: pd.DataFrame
    invalid_df: pd.DataFrame
    summary: CleaningSummary


def _read_raw_csv(csv_path: Path) -> tuple[pd.DataFrame, str]:
    """Read raw CSV handling Windows-1252/Latin-1 byte sequences (e.g., £ symbol)."""
    dtype_spec = {
        "InvoiceNo": "string",
        "StockCode": "string",
        "Description": "string",
        "CustomerID": "string",
        "Country": "string",
    }
    for enc in ("cp1252", "latin1", "utf-8"):
        try:
            df = pd.read_csv(
                csv_path,
                encoding=enc,
                dtype=dtype_spec,
                keep_default_na=True,
                na_values=["", "NA", "null", "NULL"],
            )
            return df, enc
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unable to decode {csv_path} with cp1252, latin1, or utf-8.")


def _classify_item_category(stock_codes: pd.Series) -> pd.Series:
    """Distinguish physical merchandise from postage, service/fees, and gift vouchers."""
    sc = stock_codes.fillna("").astype(str).str.strip().str.upper()
    categories = np.where(
        sc.isin(POSTAGE_STOCK_CODES),
        "Postage & Carriage",
        np.where(
            sc.isin(SERVICE_STOCK_CODES),
            "Service & Adjustments",
            np.where(sc.str.startswith("GIFT_"), "Gift Voucher", "Merchandise"),
        ),
    )
    return pd.Series(categories, index=stock_codes.index, dtype="string")


def _detect_partial_months(dates: pd.Series) -> list[str]:
    """Identify boundary months in the dataset with incomplete calendar coverage."""
    if dates.empty:
        return []
    month_periods = dates.dt.to_period("M")
    min_period = month_periods.min()
    max_period = month_periods.max()
    partial: list[str] = []

    for period in sorted(month_periods.unique()):
        if period not in (min_period, max_period):
            continue
        sub = dates[month_periods == period]
        days_in_month = calendar.monthrange(period.year, period.month)[1]
        if period == min_period and sub.dt.day.min() > 1:
            partial.append(str(period))
        elif period == max_period and sub.dt.day.max() < days_in_month:
            partial.append(str(period))
    return partial


def _add_derived_columns(
    df: pd.DataFrame,
    partial_months: set[str],
    canonical_desc_map: dict[str, str],
) -> pd.DataFrame:
    """Enrich transaction slice with revenue, temporal, market, and category features."""
    out = df.copy()
    out["Revenue"] = out["Quantity"].astype("float64") * out["UnitPrice"].astype("float64")
    out["Date"] = out["InvoiceDate"].dt.date
    out["Year"] = out["InvoiceDate"].dt.year.astype("int16")
    out["Month"] = out["InvoiceDate"].dt.month.astype("int8")
    out["MonthName"] = out["InvoiceDate"].dt.strftime("%b")
    out["MonthYear"] = out["InvoiceDate"].dt.strftime("%Y-%m")
    out["MonthYearLabel"] = out["InvoiceDate"].dt.strftime("%b %Y")
    out["DayOfWeek"] = pd.Categorical(
        out["InvoiceDate"].dt.day_name(),
        categories=DAY_ORDER,
        ordered=True,
    )
    out["DayOfWeekNum"] = out["InvoiceDate"].dt.day_of_week.astype("int8")
    out["Hour"] = out["InvoiceDate"].dt.hour.astype("int8")
    out["Market"] = np.where(
        out["Country"] == "United Kingdom",
        "Domestic (UK)",
        "International",
    )
    out["HasCustomerID"] = out["CustomerID"].notna()
    out["IsPartialMonth"] = out["MonthYear"].isin(partial_months)
    out["ItemCategory"] = _classify_item_category(out["StockCode"])
    out["IsMerchandise"] = out["ItemCategory"] == "Merchandise"
    out["ProductName"] = (
        out["StockCodeNormalized"].map(canonical_desc_map).fillna(out["Description"])
    )
    return out


def clean_retail_data(csv_path: str | Path = "data.csv") -> CleanedRetailData:
    """Load, validate, deduplicate, partition, and enrich the Online Retail dataset."""
    path = Path(csv_path)
    raw_df, encoding_used = _read_raw_csv(path)
    raw_rows, raw_columns = raw_df.shape

    missing_values_raw = {
        str(col): int(raw_df[col].isna().sum()) for col in raw_df.columns
    }

    # Remove exact row duplicates across all 8 raw fields (documented assumption:
    # identical records represent duplicate line-item logging rather than distinct sales).
    deduped = raw_df.drop_duplicates(keep="first").copy()
    exact_duplicates_removed = int(raw_rows - len(deduped))
    deduped_rows = int(len(deduped))

    # Clean text fields
    for col in ("InvoiceNo", "StockCode", "Description", "Country"):
        deduped[col] = (
            deduped[col]
            .astype("string")
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

    deduped["StockCodeNormalized"] = deduped["StockCode"].str.upper()

    # Clean CustomerID: preserve missing values as <NA>, remove trailing .0 if any
    cust_clean = (
        deduped["CustomerID"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )
    deduped["CustomerID"] = cust_clean.replace("", pd.NA)

    # Numeric coercion
    deduped["Quantity"] = pd.to_numeric(deduped["Quantity"], errors="coerce")
    deduped["UnitPrice"] = pd.to_numeric(deduped["UnitPrice"], errors="coerce")

    # Parse InvoiceDate (%m/%d/%Y %H:%M)
    parsed_dates = pd.to_datetime(
        deduped["InvoiceDate"], format="%m/%d/%Y %H:%M", errors="coerce"
    )
    if parsed_dates.isna().any():
        fallback = pd.to_datetime(deduped["InvoiceDate"], errors="coerce")
        parsed_dates = parsed_dates.fillna(fallback)

    deduped["InvoiceDate"] = parsed_dates
    invalid_date_mask = (
        deduped["InvoiceDate"].isna()
        | deduped["Quantity"].isna()
        | deduped["UnitPrice"].isna()
    )
    invalid_date_rows = int(invalid_date_mask.sum())

    valid_parsed = deduped[~invalid_date_mask].copy()
    valid_parsed["Quantity"] = valid_parsed["Quantity"].astype("int64")
    valid_parsed["UnitPrice"] = valid_parsed["UnitPrice"].astype("float64")

    # Partition transactions
    inv_upper = valid_parsed["InvoiceNo"].str.upper()
    is_cancellation = inv_upper.str.startswith("C") & (valid_parsed["Quantity"] < 0)
    is_bad_debt = inv_upper.str.startswith("A")
    is_non_c_neg_qty = (~inv_upper.str.startswith("C")) & (
        valid_parsed["Quantity"] <= 0
    )
    is_non_pos_price_pos_qty = (
        (~inv_upper.str.startswith("C"))
        & (~inv_upper.str.startswith("A"))
        & (valid_parsed["Quantity"] > 0)
        & (valid_parsed["UnitPrice"] <= 0)
    )

    is_invalid = (
        is_bad_debt
        | is_non_c_neg_qty
        | is_non_pos_price_pos_qty
        | (is_cancellation & (valid_parsed["UnitPrice"] <= 0))
    )
    is_positive_sale = (
        (~inv_upper.str.startswith("C"))
        & (~inv_upper.str.startswith("A"))
        & (valid_parsed["Quantity"] > 0)
        & (valid_parsed["UnitPrice"] > 0)
    )

    sales_raw = valid_parsed[is_positive_sale].copy()
    returns_raw = valid_parsed[is_cancellation & (valid_parsed["UnitPrice"] > 0)].copy()
    invalid_raw = pd.concat(
        [deduped[invalid_date_mask], valid_parsed[is_invalid]],
        ignore_index=True,
    )

    # Build canonical ProductName per StockCodeNormalized from positive sales
    desc_counts = (
        sales_raw.dropna(subset=["Description"])
        .groupby(["StockCodeNormalized", "Description"], observed=True)
        .size()
        .reset_index(name="cnt")
        .sort_values(["StockCodeNormalized", "cnt", "Description"], ascending=[True, False, True])
    )
    canonical_desc_map = dict(
        zip(
            desc_counts.drop_duplicates("StockCodeNormalized")["StockCodeNormalized"],
            desc_counts.drop_duplicates("StockCodeNormalized")["Description"],
        )
    )

    partial_months_list = _detect_partial_months(valid_parsed["InvoiceDate"])
    partial_months_set = set(partial_months_list)

    sales_df = _add_derived_columns(sales_raw, partial_months_set, canonical_desc_map)
    returns_df = _add_derived_columns(returns_raw, partial_months_set, canonical_desc_map)

    # Optimize categorical memory footprint for >500k records
    for df_part in (sales_df, returns_df):
        for cat_col in ("Country", "Market", "ItemCategory", "MonthName", "MonthYear", "MonthYearLabel"):
            df_part[cat_col] = df_part[cat_col].astype("category")

    invalid_df = invalid_raw.copy()
    invalid_df["Revenue"] = (
        invalid_df["Quantity"].fillna(0).astype("float64")
        * invalid_df["UnitPrice"].fillna(0).astype("float64")
    )

    cat_rev = sales_df.groupby("ItemCategory", observed=True)["Revenue"].sum().to_dict()
    cat_cnt = sales_df.groupby("ItemCategory", observed=True).size().to_dict()

    gross_sales_revenue = float(sales_df["Revenue"].sum())
    cancellation_value = float(returns_df["Revenue"].abs().sum())

    summary = CleaningSummary(
        raw_rows=int(raw_rows),
        raw_columns=int(raw_columns),
        encoding_used=encoding_used,
        missing_values_raw=missing_values_raw,
        exact_duplicates_removed=exact_duplicates_removed,
        deduped_rows=deduped_rows,
        invalid_date_rows=invalid_date_rows,
        cancellation_rows=int(len(returns_df)),
        bad_debt_adjustment_rows=int(is_bad_debt.sum()),
        non_c_negative_qty_rows=int(is_non_c_neg_qty.sum()),
        zero_or_neg_price_pos_qty_rows=int(is_non_pos_price_pos_qty.sum()),
        total_invalid_rows=int(len(invalid_df)),
        positive_sales_rows=int(len(sales_df)),
        positive_sales_missing_customer_id=int((~sales_df["HasCustomerID"]).sum()),
        positive_sales_with_customer_id=int(sales_df["HasCustomerID"].sum()),
        merchandise_rows=int(cat_cnt.get("Merchandise", 0)),
        postage_carriage_rows=int(cat_cnt.get("Postage & Carriage", 0)),
        service_adjustment_rows=int(cat_cnt.get("Service & Adjustments", 0)),
        gift_voucher_rows=int(cat_cnt.get("Gift Voucher", 0)),
        date_min=valid_parsed["InvoiceDate"].min().strftime("%Y-%m-%d %H:%M"),
        date_max=valid_parsed["InvoiceDate"].max().strftime("%Y-%m-%d %H:%M"),
        partial_months=partial_months_list,
        gross_sales_revenue=gross_sales_revenue,
        merchandise_revenue=float(cat_rev.get("Merchandise", 0.0)),
        postage_carriage_revenue=float(cat_rev.get("Postage & Carriage", 0.0)),
        service_adjustment_revenue=float(cat_rev.get("Service & Adjustments", 0.0)),
        gift_voucher_revenue=float(cat_rev.get("Gift Voucher", 0.0)),
        cancellation_value=cancellation_value,
        net_revenue_after_cancellations=gross_sales_revenue - cancellation_value,
    )

    return CleanedRetailData(
        sales_df=sales_df,
        returns_df=returns_df,
        invalid_df=invalid_df,
        summary=summary,
    )
