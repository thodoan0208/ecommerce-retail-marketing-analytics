# Executive decision memo | synthetic findings
1. Commercial performance: $6,721,474.50 net revenue and $3,576,278.85 gross profit (53.21% margin); gross sales $7,716,132 less discounts $582,285.10 and returns $412,372.40. 67,720 orders, AOV $99.25. Comparable Jan–Nov revenue $2.96M (2025) vs $3.40M (2026), +14.84%. The generator deliberately encodes growth/seasonality; not a real trend or forecast.
2. Tops lead category revenue $1.74M with 55.79% margin; Dresses 50.53% margin. Drill into unit cost, discount and return mix before changing assortment. Same-day refunds and fixed standard costs are simplifications.
3. Full-period sell-through 93.95%, turn 20.98x, GMROI 23.85x over 699 days (NOT annualized); average inventory cost $149,933, final snapshot $213,731. 1,687 attempted units unavailable; 1.14% closing-zero SKU-store-day rate. High turns can coexist with understock. Ranking unfulfilled units highlights SKU-056 and SKU-001; check SKU-store-day and lead time, do not extrapolate missed sales into revenue.
4. 1,866 Champions and 1,342 At risk customers in RFM snapshot; at risk average recency 180 days, frequency 8.1. Test win-back rather than assume churn. Recent low frequency customers might simply have entered recently.
5. Paid media spend $308,126.64; paid ROAS 6.73x, first-observed paid media CAC $89.00. TikTok Video ROAS 8.88x vs Google Search 5.11x; Meta Retargeting CAC $149.11 vs TikTok $61.21. Assigned channels are simulated, no click/order identity or incrementality. Contribution proxy $3,268,152.21 excludes non-media costs and is not net profit.

| Priority | Action / hypothesis | Validation & guardrails | Owner |
|---|---|---|---|
| 1 | Raise replenishment target for understocked high-demand SKU/store pairs | Compare matched stores or randomized eligible SKUs; unfulfilled units and fill rate, stock value, returns and gross margin | Merchandising/Inventory |
| 2 | Review low ROS/high stock SKUs for inventory transfers or markdown | Pilot staged markdown vs control; net gross profit and sell-through; avoid cannibalization/stockouts | Merchandising |
| 3 | Understand dresses margin gap | Decompose product mix, standard cost, markdown and refund rates; test discount elasticity with matched product groups | Finance/Product |
| 4 | Lifecycle win-back for high-frequency lapsed buyers | Randomized customer holdout; incremental net revenue and gross profit per eligible customer; unsubscribe/refund guardrails | CRM |
| 5 | Validate paid media efficiency and budget changes | Randomized audience/geo holdouts if feasible; incremental gross profit less media spend, not historical average ROAS; test saturation | Growth/Finance |

No real tests were conducted. All recommendations are hypotheses from a fictional generator. Before implementation, obtain actual store costs, inventory lead times, real attribution, return timing and business constraints.
