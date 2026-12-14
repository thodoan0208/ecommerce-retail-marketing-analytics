-- Q1 monthly revenue, profit and exact comparable month YOY (no partial Dec 2026)
WITH m AS (
 SELECT d.year,d.month_num,d.year_month,SUM(o.gross_cents) gross_cents,SUM(o.net_cents) net_cents,
 SUM(o.net_cogs_cents) cogs_cents,COUNT(*) orders
 FROM v_orders o JOIN dim_date d ON o.date_key=d.date_key GROUP BY d.year,d.month_num,d.year_month
)
SELECT a.year_month,a.gross_cents/100.0 gross_sales_usd,a.net_cents/100.0 net_revenue_usd,a.cogs_cents/100.0 cogs_usd,
 (a.net_cents-a.cogs_cents)/100.0 gross_profit_usd,a.orders,
 ROUND(100.0*(a.net_cents-b.net_cents)/NULLIF(b.net_cents,0),2) revenue_yoy_pct,
 ROUND(100.0*(a.net_cents-p.net_cents)/NULLIF(p.net_cents,0),2) revenue_mom_pct
FROM m a LEFT JOIN m b ON b.year=a.year-1 AND b.month_num=a.month_num
LEFT JOIN m p ON p.year_month=STRFTIME('%Y-%m',DATE(a.year_month||'-01','-1 month')) ORDER BY a.year_month;
-- Q2 sales channel performance
SELECT st.sales_channel,COUNT(*) orders,COUNT(DISTINCT o.customer_id) buyers,SUM(o.net_cents)/100.0 revenue_usd,
 SUM(o.net_cents-o.net_cogs_cents)/100.0 gross_profit_usd,
 ROUND(100.0*SUM(o.net_cents-o.net_cogs_cents)/NULLIF(SUM(o.net_cents),0),2) gross_margin_pct,
 ROUND(SUM(o.net_cents)/100.0/COUNT(*),2) aov_usd
FROM v_orders o JOIN dim_store st ON st.store_id=o.store_id GROUP BY st.sales_channel;
-- Q3 product sales and period inventory productivity (same full window, denominator daily average)
WITH sales AS (
 SELECT product_id,SUM(net_units) net_units,SUM(net_cents) net_cents,SUM(net_cogs_cents) cogs_cents FROM v_sales_lines GROUP BY product_id
), inventory AS (
 SELECT product_id,SUM(CASE WHEN date_key='2025-01-01' THEN opening_units ELSE 0 END) opening_units,SUM(receipt_units) received_units,
 SUM(closing_cost_cents)*1.0/(SELECT COUNT(*) FROM dim_date) avg_inventory_cents,
 SUM(CASE WHEN date_key='2026-11-30' THEN closing_units ELSE 0 END) ending_units,
 SUM(stockout_flag) stockout_sku_store_days,SUM(unfulfilled_units) unfulfilled_units FROM v_inventory GROUP BY product_id
)
SELECT p.sku,p.category,p.subcategory,COALESCE(s.net_units,0) net_units,COALESCE(s.net_cents,0)/100.0 revenue_usd,
 (COALESCE(s.net_cents,0)-COALESCE(s.cogs_cents,0))/100.0 gross_profit_usd,
 ROUND(100.0*(COALESCE(s.net_cents,0)-COALESCE(s.cogs_cents,0))/NULLIF(s.net_cents,0),2) margin_pct,
 ROUND(100.0*COALESCE(s.net_units,0)/NULLIF(i.opening_units+i.received_units,0),2) sell_through_pct,
 ROUND(COALESCE(s.net_units,0)*7.0/(SELECT COUNT(*) FROM dim_date),2) ros_units_week,
 ROUND(COALESCE(s.cogs_cents,0)/NULLIF(i.avg_inventory_cents,0),2) stock_turn_period,
 ROUND((COALESCE(s.net_cents,0)-COALESCE(s.cogs_cents,0))/NULLIF(i.avg_inventory_cents,0),2) gmroi_period,
 i.avg_inventory_cents/100.0 avg_inventory_cost_usd,i.ending_units,i.stockout_sku_store_days,i.unfulfilled_units
FROM dim_product p JOIN inventory i ON p.product_id=i.product_id LEFT JOIN sales s ON p.product_id=s.product_id ORDER BY revenue_usd DESC;
-- Q4 inventory snapshots by month (period end stock, average daily inventory)
WITH month_end AS (SELECT year_month,MAX(date_key) last_day FROM dim_date GROUP BY year_month)
SELECT d.year_month,p.category,
 SUM(CASE WHEN i.date_key=m.last_day THEN i.closing_cost_cents ELSE 0 END)/100.0 ending_stock_cost_usd,
 SUM(i.closing_cost_cents)/100.0/COUNT(DISTINCT i.date_key) avg_daily_stock_cost_usd,
 SUM(i.stockout_flag) stockout_sku_store_days,SUM(i.unfulfilled_units) unfulfilled_units
FROM v_inventory i JOIN dim_date d ON d.date_key=i.date_key JOIN dim_product p ON p.product_id=i.product_id JOIN month_end m ON m.year_month=d.year_month GROUP BY d.year_month,p.category ORDER BY d.year_month,p.category;
-- Q5 campaign performance. Nonpaid cost ratios undefined. No attribution of spend to product/store.
SELECT marketing_channel,campaign_name,SUM(spend_cents)/100.0 spend_usd,SUM(net_cents)/100.0 revenue_usd,SUM(orders) orders,SUM(new_buyers) new_buyers,
 CASE WHEN is_paid=1 THEN ROUND(100.0*SUM(clicks)/NULLIF(SUM(impressions),0),2) END ctr_pct,
 CASE WHEN is_paid=1 THEN ROUND(SUM(spend_cents)/100.0/NULLIF(SUM(clicks),0),2) END cpc_usd,
 CASE WHEN is_paid=1 THEN ROUND(1.0*SUM(net_cents)/NULLIF(SUM(spend_cents),0),2) END roas,
 CASE WHEN is_paid=1 THEN ROUND(SUM(spend_cents)/100.0/NULLIF(SUM(new_buyers),0),2) END paid_cac_usd,
 SUM(net_cents-net_cogs_cents-spend_cents)/100.0 contribution_usd
FROM v_marketing_daily GROUP BY marketing_channel,campaign_name,is_paid ORDER BY revenue_usd DESC;
-- Q6 customer RFM segments, snapshot only
SELECT segment,COUNT(*) customers,SUM(monetary_cents)/100.0 revenue_usd,ROUND(AVG(recency_days),1) avg_recency_days,ROUND(AVG(frequency),1) avg_orders
FROM v_customer_rfm GROUP BY segment ORDER BY revenue_usd DESC;
-- Q7 Jan-Nov comparable year-to-date revenue, margin and YoY
SELECT d.year,SUM(o.net_cents)/100.0 revenue_usd,SUM(o.net_cents-o.net_cogs_cents)/100.0 profit_usd,COUNT(*) orders
FROM v_orders o JOIN dim_date d ON d.date_key=o.date_key WHERE d.month_num<=11 GROUP BY d.year ORDER BY d.year;
-- Q8 sales by category
SELECT p.category,SUM(s.net_units) net_units,SUM(s.net_cents)/100.0 revenue_usd,SUM(s.net_cents-s.net_cogs_cents)/100.0 gross_profit_usd,
 ROUND(100.0*SUM(s.net_cents-s.net_cogs_cents)/NULLIF(SUM(s.net_cents),0),2) margin_pct
FROM v_sales_lines s JOIN dim_product p ON p.product_id=s.product_id GROUP BY p.category ORDER BY revenue_usd DESC;
