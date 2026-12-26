# Online Retail — Business Sales Performance Analytics

An interactive, executive-grade Business Intelligence (BI) dashboard and data analytics pipeline built for **Future Interns Data Science & Analytics Internship — Task 1 (2026)**. Powered by **Python**, **Pandas**, **Plotly**, and **Streamlit**, every KPI, chart, and recommendation is computed directly from the cleaned `data.csv` transaction log (541,909 raw records).

---

## Project Overview & Business Objectives

Online and omni-channel retailers generate hundreds of thousands of line-item transactions containing duplicates, cancellations, accounting adjustments, missing customer identifiers, and shipping/fee entries mixed alongside physical merchandise. Without rigorous data engineering, headline revenue and product rankings become distorted.

**Core Objectives:**
1. **Audit & Clean** raw retail transactions while documenting every data quality assumption and retaining unidentified guest orders for accurate revenue accounting.
2. **Separate Signals** by isolating cancellations (`C`-prefixed credit notes), invalid/zero-price write-offs, bad-debt adjustments (`A`-prefixed entries), and postage/service fees from genuine merchandise sales.
3. **Measure Performance** across 9+ core commercial KPIs in British Pounds (`£`) with dynamic multi-dimensional filtering.
4. **Deliver Decision Support** via a dark-navy executive BI interface across 8 dedicated analytical pages, supported by 10 data-backed insights and 10 actionable recommendations.

---

## Dataset Description

- **Source:** `data.csv` (UCI / UK-based Online Retail transactional dataset; **541,909 rows × 8 columns**).
- **Time Window:** `2010-12-01 08:26` to `2011-12-09 12:50` *(note: December 2011 is an incomplete 9-day month)*.
- **Schema:** `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.
- **Encoding:** Windows-1252 (`cp1252`) due to `£` currency byte sequences (`0xA3`) in gift voucher descriptions.

---

## Methodology

1. **Ingestion & Encoding Handling:** Read with `cp1252` encoding and parse `InvoiceDate` (`%m/%d/%Y %H:%M`).
2. **Exact Deduplication:** Remove **5,268** identical full-row duplicates -> **536,641** unique line items.
3. **Transaction Partitioning:**
   - **Valid Positive Sales (`524,877` rows):** Non-`C`, non-`A` invoices with `Quantity > 0` and `UnitPrice > 0`. Transactions missing `CustomerID` (`132,185` sales rows) are **retained** for revenue completeness.
   - **Cancellations / Credit Notes (`9,251` rows):** `C`-prefixed invoices (`Quantity < 0`, `UnitPrice > 0`) tracked separately for return & fee-reversal analysis.
   - **Invalid / Adjustments (`2,513` rows):** Bad-debt entries (`A563185–A563187`), zero-price inventory write-offs (`1,336` rows), and zero-price positive-quantity entries (`1,174` rows).
4. **Feature Engineering:** `Revenue = Quantity × UnitPrice`, `Year`, `Month`, `MonthYear`, `DayOfWeek`, `Hour`, `Market` (`Domestic (UK)` vs `International`), `IsPartialMonth`, canonical `ProductName`, and `ItemCategory` (`Merchandise`, `Postage & Carriage`, `Service & Adjustments`, `Gift Voucher`).

See [reports/data_cleaning_summary.md](reports/data_cleaning_summary.md) for the complete audit trail.

---

## Technology Stack

- **Language:** Python 3.12
- **Data Processing:** Pandas, NumPy
- **Visualizations:** Plotly (`graph_objects` & `express`)
- **Web Application:** Streamlit (`@st.cache_data` caching for >500k records)
- **Testing:** Pytest

---

## Key Performance Indicators (Full Cleaned Dataset)

| Metric | Value |
|---|---:|
| **Total Gross Revenue** | **£10,631,048.74** |
| **Merchandise-Only Revenue** | **£10,247,219.32** (96.39%) |
| **Net Revenue After Cancellations** | **£9,737,069.01** |
| **Total Orders** | **19,959** |
| **Total Quantity Sold** | **5,572,419** units |
| **Unique Identified Customers** | **4,338** (83.60% of gross revenue) |
| **Average Order Value (AOV)** | **£532.64** |
| **Total Countries / Territories** | **38** |
| **Total Active SKUs** | **3,811** (3,799 merchandise) |
| **Latest Complete-Month Growth (`Nov 2011`)** | **+30.63% MoM** |
| **Domestic (UK) vs International Share** | **84.57%** vs **15.43%** |

---

## Key Findings & Recommendations

- **Q4 Surge & Partial Dec Caveat:** Complete-month revenue climbed 187.8% from Feb 2011 (£522.5k) to Nov 2011 (£1.50M). Dec 2011 (£637.8k) covers only 9 days and is explicitly flagged as partial.
- **Hero Products vs Postage:** `REGENCY CAKESTAND 3 TIER` (£174,156.54) leads genuine merchandise revenue; isolating `DOTCOM POSTAGE` and `POSTAGE` (£291.4k combined with `C2`) keeps product rankings accurate.
- **Wholesale Concentration:** Top 10% of identified customers drive **61.45%** of identified revenue; high-frequency buyers (10+ orders, 391 accounts) generate **51.31%**.
- **Fee & Bulk-Order Cancellation Risk:** 45.43% (£406.1k) of C-prefixed cancellation value comes from service/fee reversals (`AMAZONFEE`, `Manual`), while two bulk orders (`PAPER CRAFT , LITTLE BIRDIE` £168.5k and `MEDIUM CERAMIC TOP STORAGE JAR` £77.5k) dominate merchandise cancellations.

Full details and all 10 strategic recommendations are documented in [reports/business_insights.md](reports/business_insights.md).

---

## Dashboard Preview & Pages

Designed with a custom dark-navy executive BI theme (`#0F172A` background, `#1E293B` cards, `#2DD4BF` teal & `#60A5FA` blue accents):

1. **Executive Overview** — 8 KPI cards, partial-month notice, monthly revenue/order trajectory, UK vs International donut, top merchandise SKUs, and top export markets.
2. **Sales and Revenue Analysis** — MoM growth rate (complete months), merchandise vs fee breakdown, monthly orders & AOV, weekday dispatch cadence, and hourly profile.
3. **Product Performance** — Top 10 by revenue & quantity, postage/service toggle, volume-vs-revenue scatter, and top 50 SKU table.
4. **Geographic Analysis** — Global choropleth map, Domestic vs International split, top countries & international markets, and 38-country table.
5. **Customer Analysis** — Identified vs guest revenue split, order frequency buckets, buyer segments, spend-vs-orders scatter, and top 15 accounts.
6. **Returns and Cancellations** — Monthly cancellation rate, merchandise vs service/fee breakdown, top cancelled items, and country cancellation rates.
7. **Business Insights and Recommendations** — 10 dynamically computed insights, 10 prioritized recommendations, and dataset limitations.
8. **Data Quality and Methodology** — End-to-end row audit, missing value policy, item classification rules, and invalid record inspection.

*(To add screenshots after deploying, capture views of the running dashboard into a `docs/` folder and embed them here.)*

---

## Project Structure

```text
.
├── .streamlit/
│   └── config.toml                # Dark-navy Streamlit theme & server config
├── reports/
│   ├── business_insights.md       # 10 insights, 10 recommendations & limitations
│   └── data_cleaning_summary.md   # Complete cleaning & anomaly audit report
├── tests/
│   └── test_analytics.py          # Unit & integration tests for cleaning & KPIs
├── app.py                         # Interactive 8-page Streamlit BI dashboard
├── data_cleaning.py               # Encoding-safe loader, deduplication & features
├── analysis.py                    # Dynamic KPI, cohort, geo & returns analytics
├── requirements.txt               # Python dependencies
├── .gitignore
├── data.csv                       # Original dataset (unmodified)
└── README.md
```

---

## Installation & Local Execution

```bash
# 1. Create and activate virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run automated tests
pytest -v

# 4. Launch the Streamlit dashboard
streamlit run app.py
```

---

## Streamlit Community Cloud Deployment

1. Push this repository (including `app.py`, `data_cleaning.py`, `analysis.py`, `requirements.txt`, `.streamlit/config.toml`, and `data.csv` via Git / Git LFS if needed) to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and select **Create app**.
3. Choose your repository, branch, and set **Main file path** to `app.py`.
4. Click **Deploy** — Streamlit Community Cloud automatically reads `requirements.txt` and `.streamlit/config.toml`.
