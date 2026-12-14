# Metric contract
Use ratios of sums and return blank when denominator is zero. USD and period-level values, not annualized unless explicitly stated.
| Metric | Formula / scope |
|---|---|
| Gross Sales | sum(list price × units sold) before discounts/returns |
| Net Revenue | gross sales − discounts − refunds |
| Net COGS | net units × standard cost; returns restore stock at cost |
| Gross Profit | net revenue − net COGS |
| Gross Margin % | gross profit / net revenue |
| Orders | distinct placed order IDs; across products not additive |
| AOV | net revenue / distinct orders |
| UPT | net units / distinct orders |
| Return Units % | returned / gross sold units |
| Refund Value % | refunds / post-discount gross sales |
| YoY/MoM | current comparable month revenue / prior year/month revenue − 1 |
| Sell-through % | net units sold / (first-day opening units + receipts), contiguous period |
| ROS | net units / (calendar days selected / 7); per week across selected stores |
| Closing Inventory | last selected date closing units × unit cost; snapshot |
| Average Inventory Cost | average across calendar dates of total closing stock cost, not average SKU rows |
| Stock Turn | period net COGS / average inventory cost; not annualized |
| GMROI | period gross profit / average inventory cost; not annualized |
| Stockout SKU-store-day % | count closing-zero records / SKU-store-day records; closing stockout proxy, not full-day OOS |
| Unfulfilled Units | attempted units unavailable; simulated demand, not missed revenue |
| Observed buyers | distinct customers with order within filter |
| First observed buyers | customer with first order in full dataset, assigned once |
| RFM recency | days since last order as of Nov 30 2026 |
| RFM frequency | number of distinct placed orders in full period |
| RFM monetary | net revenue full period |
| CTR/CPC/CPM | clicks/impressions; paid spend/clicks; paid spend/impressions × 1000 |
| Paid ROAS | paid-attributed net revenue / paid media spend |
| Paid media CAC | paid spend / first-observed paid buyers; not fully loaded |
| Paid CPA | paid spend / attributed orders |
| MER | all-channel net revenue / paid media spend; not paid ROAS |
| Contribution proxy | net revenue − net COGS − media spend; excludes operating expenses |
RFM uses NTILE(5) deterministic ties by customer_id; equal values may receive differing quintiles. RFM tags describe past behavior, not prediction. No true causal attribution, long-run LTV, lost-sales forecast or optimal inventory algorithm.
