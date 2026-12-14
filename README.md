# Project 03 — E-commerce & Retail Marketing Analytics
**Fashion Retail Intelligence | SQL · Data Warehouse · Python · Power BI**  
Personal portfolio by Doan Ngoc Anh Tho — Middle–Senior Data Analyst case study. All data are synthetic; no actual employer, financial or customer data is represented.

![Commercial overview — generated from SQL outputs](assets/dashboard_overview.png)
![Inventory and growth — generated from SQL outputs](assets/dashboard_inventory_growth.png)

## Business scenario
A fictional omnichannel fashion retailer operates one online warehouse and three physical stores. Leadership needs to monitor sales, gross profitability, inventory productivity, customer RFM and paid media performance. Data cover January 2025–November 2026 (699 days, USD). The incomplete 2026 year is compared with Jan–Nov 2025, not the full previous year.

| Metric | Verified synthetic output |
|---|---:|
| Gross sales | $7,716,132.00 |
| Net revenue | $6,721,474.50 |
| Gross profit / margin | $3,576,278.85 / 53.21% |
| Orders / observed buyers | 67,720 / 11,678 |
| AOV | $99.25 |
| Comparable Jan–Nov revenue YoY | +14.84% |
| Average inventory cost / closing cost | $149,933.40 / $213,731.00 |
| Sell-through | 93.95% |
| Stock turn / GMROI (699 days, not annualized) | 20.98x / 23.85x |
| Paid ROAS / paid media CAC | 6.73x / $89.00 |

High inventory turnover may coincide with stockouts; low ROS and high ending stock merit assortment review. Paid attributed ROAS is not causal lift. See [decision memo](docs/business_recommendations.md).

## Architecture & data model
![Architecture](assets/architecture.png)
![Logical star schema](assets/star_schema.png)

Nine source tables: five dimensions and four facts (order header, order line, daily SKU-store inventory, daily campaign advertising). 95,488 line items; 167,760 inventory snapshots; 60 SKUs, 4 stores, 7 campaigns, 12,000 generated customer profiles. Labels, ages, product, costs and behavior are completely fictional.

Key design: keep fact grains separate, flatten headers into line-grain sales for BI, aggregate orders before joining ads, use complete daily inventory spine, value ending stock and daily-average stock correctly. RFM is a standalone as-of snapshot. SQL uses SQLite with primary/foreign keys, CHECK constraints, CTEs and window functions.

## Reproduce locally
From repository root (Python 3.10+):

    python -m pip install -r requirements.txt
    python -m src.generate
    python -m src.pipeline
    python -m unittest discover -v
    python -m src.analyze

Raw and processed CSVs included: regeneration optional (seed 42). Python includes SQLite, no account/database credentials required. SQL ran on SQLite; PostgreSQL/BigQuery would require syntax changes for date functions and schema/loader; not tested there.

## Google Colab
Upload notebook 01_retail_warehouse_quality.ipynb, Run all and upload delivered ZIP when prompted; extracts to /content/ecommerce-retail-marketing-analytics. Then open 02_sales_profitability.ipynb, 03_inventory_merchandising.ipynb, 04_customer_marketing_insights.ipynb (reuse runtime or upload ZIP). All four notebook code cells executed locally; Colab interface itself not tested. Notebooks independently compare pandas monthly net sales, counts, inventory values and sell-through to SQL.

## Power BI report
Six pages inspired by the user's requested functional dashboard categories, with distinct visual design: Snapshot Overview, Sales Analysis, Profitability, Product & Inventory, Customer Insights, Marketing & Advanced Insights. See [dashboard build specification](powerbi/dashboard_spec.md) and DAX measures. Previews above are generated in Python, not actual Power BI screenshots. No PBIX or Power BI native runtime validation.

## Repository map
| Path | Content |
|---|---|
| data/raw | 9 synthetic CSV tables |
| data/processed | 4 BI-ready views |
| sql | DDL, transformation views, 8 executed analytical queries |
| src | reproducible generator, ingestion pipeline, visualization |
| notebooks | 4 locally executed Colab-ready notebooks with outputs |
| tests | 20 automated QA tests |
| reports | SQL reports, executive KPIs, validation log, versions |
| powerbi | DAX and six-page plan |
| docs | business case, metric contract, data dictionary, recommendations, diagrams and Vietnamese guide |
| assets | 2 static dashboard previews, architecture, logical schema |

## Quality assurance
All 20 local tests pass: PK/FK, inventory spine and continuity, inventory unit ledger, line sales/returns/COGS, order and buyer counts, revenue/spend, marketing eligibility, RFM and all queries. Tests recreate an in-memory warehouse. See reports/test_results.txt and requirements-tested.txt.

## Limitations / ethical use
- Data intentionally encoded growth, seasonality, return rate and replenishment differences. No verified commercial results, causal lift or forecast.
- Same-day resellable returns/refunds, fixed product cost, no taxes/fulfillment/overhead; gross profit and contribution proxy are not net profit.
- Inventory sell-through uses net units / (opening + receipts) for contiguous selected window. ROS per calendar week, stock turn/GMROI over selected period, not annualized. Closing stock semi-additive; closing-zero flag is a proxy; unfulfilled attempted units not lost revenue.
- Single assigned campaign per order, paid campaigns online only, no user-level click IDs. No product/store spend allocation. CAC counts first observed purchasers, possibly left-censored. No platform API data, cross-device matching or incrementality.
- RFM NTILE deterministic ties, descriptive full-observation snapshot, not churn prediction. Dataset has fictional IDs, no real customer data.
- Power BI DAX specification is not native runtime-tested; SQL local execution and notebook code verification are documented, not cloud deployment. Repository not published.

## Study and interview
[Hướng dẫn thực hành tiếng Việt](docs/learning_guide_vi.md). Explain facts versus dimensions, distinct counts, snapshots, data reconciliation, margin, merchandise actions and experimental validation. Present as personal synthetic work only after reproducing and understanding it.
