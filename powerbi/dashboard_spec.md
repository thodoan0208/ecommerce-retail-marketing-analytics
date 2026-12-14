# Power BI: 6-page fashion retail report (design specification)
Visual direction: original cream/ink/teal palette, ample whitespace, horizontal navigation, readable cards. The supplied reference informs functional page categories only. Python previews are not actual Power BI screenshots; no PBIX is provided.

## Model
Import data/processed/sales_lines.csv as Sales, inventory.csv as Inventory, marketing_daily.csv as Marketing, customer_rfm.csv as RFM. Import data/raw/dim_date.csv as Date (rename date_key to Date and set Date type, mark date table), dim_product as Product, dim_store as Store, dim_customer as Customer, dim_campaign as Campaign. Cast every fact date_key to Date, monetary cents to whole number. Use single-direction 1:* relationships.
- Date[Date] → Sales[date_key], Inventory[date_key], Marketing[date_key].
- Product[product_id] → Sales[product_id], Inventory[product_id].
- Store[store_id] → Sales[store_id], Inventory[store_id].
- Customer[customer_id] → Sales[customer_id]. Keep RFM disconnected as a standalone snapshot.
- Campaign[campaign_id] → Sales[campaign_id], Marketing[campaign_id].
- Never connect fact tables directly. RFM is an as-of snapshot, not filtered by Date, Store, Product or Campaign. Marketing spend has no product/store/customer allocation. Inventory no campaign/customer relationship. Use page-specific slicers, do not synchronize incompatible filters; include notes. For inventory ratios use contiguous Date ranges and only Date/Product/Store filters. Sales counts distinct IDs, not sums of product counts.
- Paste each DAX measure from measures.dax separately. USD with cents, % measures percentage format; turn and GMROI expressed in x per selected period, NOT annualized. Use Date[year_month] sorted by date.

## 1 — Snapshot Overview (16:9)
Top Date, Store channel, Category slicers. Cards: Gross Sales, Net Revenue, Gross Profit, Margin, Orders, AOV. Trend net revenue by year_month. Category revenue and Sales Channel revenue bars; compact summary table. No spend KPI when activity filtered by product/store.
## 2 — Sales Analysis
Date, Store, Category, Subcategory. Cards Net Revenue, Orders, Net Units, AOV, UPT. Monthly trend with prior-year comparison; YoY and MoM separate percentage visuals (not on USD axis). Compare Jan–Nov 2025 vs Jan–Nov 2026 explicitly; don't compare full 2025 to incomplete 2026. Store breakdown; store × category matrix; order counts not additive across category.
## 3 — Profitability
Same slicers. Cards Gross Profit, Net COGS, Gross Margin, Refund Value %. Waterfall Gross Sales → Discounts → Refunds → Net Revenue → Net COGS → Gross Profit (use signs, mark subtotals correctly). Category scatter revenue vs gross margin; product table, markdown/return indicators.
## 4 — Product & Inventory
Date slicer Between, Store, Category, SKU. Cards Closing Stock Cost (last selected date), Average Inventory Cost, Sell-through, ROS, Stock Turn Period, GMROI Period. SKU matrix net units, ending stock, stockout days, unfulfilled units, GMROI. Scatter sell-through × GMROI; stockout table. Review low ROS/high stock and stockouts, not blanket markdown. Never sum daily closing stock across time.
## 5 — Customer Insights
Date/Store/Product only on sales-based visuals (Orders, Buyers, New Observed Buyers, AOV). RFM snapshot as of Nov 30 2026 displayed separately; no temporal/store/product slicer interaction. RFM segment count/revenue bar and recency/frequency matrix. Customer demographics are fictional.
## 6 — Marketing & Advanced Insights
Date and Campaign/Marketing Channel slicers ONLY. Cards Media Spend, Paid ROAS, Paid Media CAC, Contribution Proxy; trend spend vs paid attributed revenue; table campaign by CTR/CPC/CPA/CAC, ROAS, contribution. Organic/Email/Walk-in paid ratios blank. Compare paid vs nonpaid without assigning campaign cost to store/SKU. Acquisition costs media-only, not causal; contribution proxy not net profit.
## Acceptance
Default all dates totals match reports/executive_kpis.csv. Check Jan–Nov YoY with comparable_ytd.csv. Compare SKU rows with product_performance.csv for full-period date range. All-day averages across store/SKU sums, ending stock only final date. Compare marketing to campaign_scorecard.csv; verify free-channel blank cost ratios; check sales channel/category distinct orders. RFM segment counts match customer_segments.csv. Power BI runtime unavailable, DAX and layouts not natively tested.
