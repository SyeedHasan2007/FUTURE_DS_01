# Business Insights & Strategic Recommendations

**Project:** Online Retail — Business Sales Performance Analytics (Future Interns Task 1, 2026)  
**Scope:** 524,877 cleaned positive sales transactions and 9,251 cancellation/credit-note lines (`2010-12-01` to `2011-12-09`)  
**Currency:** British Pounds (£)

---

## 1. Executive KPI Snapshot (Actual Calculated Metrics)

| KPI | Value |
|---|---|
| **Total Gross Revenue** | £10,631,048.74 |
| **Merchandise-Only Revenue** | £10,247,219.32 (96.39% of gross) |
| **Postage, Carriage & Service Revenue** | £383,829.42 (3.61% of gross) |
| **Cancellations & Credit Notes** | £893,979.73 (8.41% of gross; 3,836 C-invoices) |
| **Net Revenue After Cancellations** | £9,737,069.01 |
| **Total Orders** | 19,959 |
| **Total Quantity Sold** | 5,572,419 units |
| **Average Order Value (AOV)** | £532.64 |
| **Unique Identified Customers** | 4,338 (driving 83.60% / £8,887,208.89 of gross revenue) |
| **Total Countries / Territories** | 38 |
| **Total Active SKUs** | 3,811 (3,799 physical merchandise SKUs) |
| **Latest Complete-Month MoM Growth (`Nov 2011`)** | +30.63% (Avg complete-month MoM: +8.49%) |
| **Domestic (UK) vs International Share** | 84.57% (£8,990,682.03) vs 15.43% (£1,640,366.71) |

---

## 2. Ten Data-Backed Business Insights

1. **Pronounced Q4 Seasonal Demand Surge (Complete Months):** Across complete calendar months, gross revenue more than doubled (+187.8%) from the February 2011 trough (**£522,545.56**, 1,100 orders) to the November 2011 peak (**£1,503,866.78**, 2,769 orders), driven by sharp autumn restocking in September (+41.47% MoM to £1,056,435.19), October (+8.98% MoM to £1,151,263.73), and November (+30.63% MoM).
2. **Incomplete December 2011 Must Be Separated from Full-Month Comparisons:** December 2011 records **£637,790.33** across **819** orders, but the dataset terminates on **December 9, 2011**. Treating Dec 2011 as a full month creates an artificial revenue collapse and distorts MoM growth calculations.
3. **Postage & Service Charges Materially Affect Unfiltered Rankings:** Physical merchandise generates **£10,247,219.32** (96.39%), while postage/carriage (**£291,401.65**) and service adjustments (**£91,741.96**) account for **£383,143.61**. Excluding non-merchandise codes prevents `DOTCOM POSTAGE` (£206k+) and `POSTAGE` from eclipsing real products.
4. **Hero Merchandise SKUs Anchor Revenue While Low-Ticket Items Drive Volume:** Across 3,799 merchandise SKUs, `REGENCY CAKESTAND 3 TIER` is the #1 genuine multi-order revenue driver (**£174,156.54** across 1,988 orders, avg £12.57/unit), followed by `WHITE HANGING HEART T-LIGHT HOLDER` (**£106,415.23**, 2,265 orders) and `PARTY BUNTING` (**£99,445.23**, 1,685 orders). By unit volume, `POPCORN HOLDER` (56,898 units) and `WORLD WAR 2 GLIDERS ASSTD DESIGNS` (54,951 units) show high bulk-pack turnover.
5. **High Domestic Concentration Alongside Strong European & APAC Export Hubs:** The UK generates **84.57%** (£8,990,682.03) of revenue. Within the **£1,640,366.71** international segment, the top 4 countries—**Netherlands** (£285,446.34), **EIRE** (£283,140.52), **Germany** (£228,678.40), and **France** (£209,625.37)—contribute **61.38%** of all export revenue, with **Australia** (£138,453.81) leading non-European sales.
6. **Wholesale Purchasing Signatures in Export Markets:** Export AOV dramatically exceeds the UK/overall AOV (£532.64) in key territories: **Netherlands** averages **£3,036.66/order** across just 9 identified customers, **Australia** averages **£2,429.01/order** (9 customers), and **Japan** averages **£1,969.28/order** (8 customers), indicating B2B/distributor relationships rather than individual consumer baskets.
7. **Extreme Pareto & High-Frequency Cohort Concentration:** Among 4,338 identified customers, the **top 10% (434 customers) generate 61.45%** of identified revenue. Furthermore, **391 high-frequency accounts (10+ orders, 9.0% of customers)** contribute **£4,560,301.78 (51.31%)**, whereas **1,493 one-time buyers (34.4%)** contribute only **£613,989.56 (6.91%)**.
8. **Material Unidentified / Guest Checkout Revenue Blind Spot:** **132,185** valid sales lines (**1,427** orders) lack a `CustomerID`, representing **£1,743,839.85 (16.40% of gross sales)** at an average of **£1,222.03/order**. Retaining these rows is essential for accurate top-line reporting, yet the missing IDs prevent retention and cohort tracking on one-sixth of revenue.
9. **Weekday B2B Fulfillment Rhythm with Zero Saturday Activity:** Revenue peaks on **Thursday** (£2,199,292.57; 4,246 orders) and **Tuesday** (£2,175,700.51; highest weekday AOV at £612.18). **Saturday records 0 orders (£0.00)**, and Sunday contributes just **7.59%** (£806,790.78; lowest AOV £366.06), consistent with a Mon–Fri warehouse dispatch and trade invoicing schedule.
10. **Cancellations Are Heavily Skewed by Fee Reversals and Isolated Mega-Orders:** Of **£893,979.73** in C-prefixed cancellations (8.41% of gross revenue), **45.43% (£406,139.04)** is not merchandise returns at all—it consists of `Service & Adjustments` such as `AMAZONFEE` (£235,281.59) and `Manual` (`M`, £146,784.46). Meanwhile, two single-customer bulk reversals—`PAPER CRAFT , LITTLE BIRDIE` (**£168,469.60**, 80,995 units in Dec 2011) and `MEDIUM CERAMIC TOP STORAGE JAR` (**£77,479.64**, 74,494 units in Jan 2011)—account for over half of all merchandise cancellations (£475,901.16) and explain the abnormal cancellation spikes in Jan 2011 (19.04%) and Dec 2011 (32.16%).

---

## 3. Ten Actionable Recommendations

| Priority | Focus Area | Action | Quantified Rationale & Expected Impact |
|---|---|---|---|
| **High** | Q4 Inventory & Working Capital | Pre-build safety stock and supplier commitments by **August** for top Q4 and evergreen SKUs | Captures the Sep–Nov +187.8% seasonal surge vs Feb trough without stockouts |
| **High** | Key-Account Retention | Establish a dedicated VIP/Wholesale Account Program for the **391 accounts (10+ orders)** and top 10% spenders | Protects the cohort generating **51.31%–61.45%** of identified customer revenue |
| **High** | Order Risk & Credit Controls | Implement deposit requirements or credit-limit approvals for single-SKU orders exceeding **£10,000 or 5,000 units** | Prevents catastrophic bulk reversals like the £168.5k Dec 2011 and £77.5k Jan 2011 cancellations |
| **High** | Customer Identity Capture | Require account registration or trade-ID linking on all checkout and POS workflows | Closes the **£1.74M (16.40%)** unidentified revenue blind spot for CRM retention campaigns |
| **Medium** | International Expansion | Replicate the Netherlands/EIRE/Germany wholesale distributor model in **Switzerland, Spain, Belgium, Sweden, and Japan** | Capitalizes on proven high-AOV (£1,057–£3,037) B2B export unit economics |
| **Medium** | Marketplace & Fee Governance | Separate `AMAZONFEE`, `BANK CHARGES`, `CRUK`, and `Manual` credits into an operating expense ledger rather than sales returns | Eliminates the **£406.1k (45.4%)** distortion in customer return rate reporting |
| **Medium** | Warehouse & Fulfillment Ops | Align picking/packing shifts to **Tuesday–Thursday peak demand** (41.2% of weekly revenue) and evaluate Saturday cutoffs | Improves dispatch throughput and tests incremental weekend fulfillment capacity |
| **Medium** | Merchandising & Cross-Sell | Bundle high-velocity low-ticket SKUs (`POPCORN HOLDER`, cake cases, bird ornaments) with core giftware (`REGENCY CAKESTAND`) | Converts **1,493 one-time buyers** (6.91% of revenue) into repeat purchasers |
| **Medium** | High-Return Export Review | Audit manual adjustments and fulfillment quality in **Singapore** (57.14% cancel rate), **USA** (51.66%), and **Hong Kong** (36.01%) | Resolves cross-border fee/cancellation friction before scaling marketing spend |
| **Low** | ERP & Margin Instrumentation | Capture unit COGS, freight cost, and official product categories in future transaction exports | Enables true Gross Margin (£ / %) and product-category profitability analytics |

---

## 4. Dataset Limitations

- **No Cost or Profit Data:** The dataset provides `Quantity` and `UnitPrice` only; product COGS, freight expenses, marketing spend, and net profit margins cannot be computed and are intentionally omitted rather than fabricated.
- **No Product Taxonomy:** Raw records lack category/department columns; only an operational distinction between physical merchandise, postage/carriage, service/adjustments, and gift vouchers can be reliably derived from `StockCode`.
- **Incomplete Final Month:** December 2011 contains data only through **December 9, 2011 (12:50)** and cannot be compared directly against full 30/31-day months.
- **Missing Customer IDs:** 24.93% of raw rows lack `CustomerID` (16.40% of gross positive sales revenue), limiting customer-level retention/RFM metrics to the 4,338 identified accounts.
