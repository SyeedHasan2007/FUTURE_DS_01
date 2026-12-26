# Data Cleaning & Quality Audit Summary

**Project:** Online Retail — Business Sales Performance Analytics (Future Interns Task 1, 2026)  
**Source File:** `data.csv` (original file preserved unmodified)  
**Pipeline Module:** `data_cleaning.py`

---

## 1. Raw Dataset Inspection

| Attribute | Observed Value | Notes |
|---|---|---|
| Raw Row Count | 541,909 | Line-item retail transactions |
| Raw Column Count | 8 | `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country` |
| File Encoding | `cp1252` (Windows-1252) | Raw CSV fails strict `utf-8` decoding at byte `0xA3` (`£` in gift voucher descriptions); parsed cleanly with `cp1252` |
| Date Format | `%m/%d/%Y %H:%M` | 100% of rows parse validly (`0` unparseable dates) |
| Coverage Window | `2010-12-01 08:26` to `2011-12-09 12:50` | 12 full calendar months + 1 incomplete month (`2011-12`, Dec 1–9 only) |
| Distinct Countries / Territories | 38 | Includes `United Kingdom`, 36 named international markets/regions, and `Unspecified` |

---

## 2. Missing Values Audit (Raw Dataset)

| Column | Missing Count | Missing % | Handling Policy |
|---|---:|---:|---|
| `InvoiceNo` | 0 | 0.00% | Normalized with whitespace stripping |
| `StockCode` | 0 | 0.00% | Normalized to uppercase `StockCodeNormalized` |
| `Description` | 1,454 | 0.27% | All 1,454 missing descriptions occur in zero-price/adjustment rows; **0** valid positive sales rows lack a description |
| `Quantity` | 0 | 0.00% | Cast to `int64` |
| `InvoiceDate` | 0 | 0.00% | Parsed to `datetime64` |
| `UnitPrice` | 0 | 0.00% | Cast to `float64` |
| `CustomerID` | 135,080 | 24.93% | **Retained** in positive sales (`132,185` sales rows) for total revenue accuracy; normalized to string ID without `.0` suffix; excluded only from CustomerID-level aggregations |
| `Country` | 0 | 0.00% | Standardized whitespace |

---

## 3. Deduplication & Transaction Partitioning

### Documented Deduplication Assumption
- **Exact Duplicate Removal:** `5,268` rows were identical across all 8 raw columns (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`).
- **Assumption:** Exact full-row duplicates represent duplicate system exports or double-logged line items rather than intentional separate purchases (distinct items or quantities on an invoice differ in `StockCode` or `Quantity`). Keeping the first occurrence yields **536,641** unique line items.

### Partitioning Breakdown (From 536,641 Deduplicated Rows)

| Partition | Row Count | Definition & Business Meaning |
|---|---:|---|
| **Valid Positive Sales (`sales_df`)** | **524,877** | `InvoiceNo` not starting with `C` or `A`, `Quantity > 0`, `UnitPrice > 0`. Gross Revenue: **£10,631,048.74** |
| **Cancellations & Credit Notes (`returns_df`)** | **9,251** | `InvoiceNo` starting with `C`, `Quantity < 0`, `UnitPrice > 0` (`3,836` C-invoices). Cancelled Value: **£893,979.73** |
| **Invalid / Non-Sales Adjustments (`invalid_df`)** | **2,513** | Excluded from sales KPIs (detailed below) |

### Invalid / Excluded Rows Detail (`2,513` rows)

| Sub-Type | Row Count | Details |
|---|---:|---|
| Bad Debt Accounting Adjustments | 3 | `InvoiceNo` starting with `A` (`A563185`, `A563186`, `A563187`), `StockCode = 'B'` (`Adjust bad debt`), `UnitPrice = ±£11,062.06` |
| Non-C Negative Quantity Write-offs | 1,336 | `Quantity <= 0` without `C` prefix; all 1,336 rows have `UnitPrice = £0.00` (inventory damage/check/write-off entries) |
| Zero / Non-Positive Price Sales | 1,174 | `Quantity > 0` with `UnitPrice <= 0` (complimentary or unpriced entries) |

---

## 4. Feature Engineering & Item Classification

The following derived columns were added cleanly in `data_cleaning.py`:
- `Revenue = Quantity * UnitPrice` (`float64` precision)
- `Date`, `Year`, `Month`, `MonthName`, `MonthYear` (`YYYY-MM`), `MonthYearLabel`, `DayOfWeek`, `Hour`
- `Market`: `'Domestic (UK)'` when `Country == 'United Kingdom'`, else `'International'`
- `HasCustomerID`: Boolean indicating identified vs. guest/unidentified checkout
- `IsPartialMonth`: Dynamically flags incomplete boundary months (`2011-12`, covering Dec 1–9 only)
- `ProductName`: Canonical most-frequent description per `StockCodeNormalized` (preventing 207 multi-description SKUs from splitting in product rankings)
- `ItemCategory` & `IsMerchandise`: Separates physical merchandise from postage, service fees, and gift vouchers:

| Item Category | Positive Sales Rows | Gross Revenue (£) | Share of Gross Revenue | StockCodes Included |
|---|---:|---:|---:|---|
| **Merchandise** | 522,540 | £10,247,219.32 | 96.39% | Standard SKUs, `DCGS*`, `PADS` |
| **Postage & Carriage** | 1,973 | £291,401.65 | 2.74% | `POST`, `DOT` (Dotcom Postage), `C2` (Carriage) |
| **Service & Adjustments** | 333 | £91,741.96 | 0.86% | `M` (Manual), `D` (Discount), `S` (Samples), `BANK CHARGES`, `AMAZONFEE`, `CRUK`, `B` |
| **Gift Voucher** | 31 | £685.81 | 0.01% | `GIFT_0001_*` |
