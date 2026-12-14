-- Order rank calculated before filtering to correctly identify first observed order.
CREATE VIEW v_orders AS
WITH amounts AS (
 SELECT order_id,SUM(units_sold) units_sold,SUM(units_returned) units_returned,
 SUM(gross_cents) gross_cents,SUM(discount_cents) discount_cents,SUM(refund_cents) refund_cents,SUM(net_cogs_cents) net_cogs_cents
 FROM fact_order_lines GROUP BY order_id
)
SELECT o.*,a.units_sold,a.units_returned,a.gross_cents,a.discount_cents,a.refund_cents,a.net_cogs_cents,
 a.gross_cents-a.discount_cents-a.refund_cents net_cents,
 ROW_NUMBER() OVER(PARTITION BY o.customer_id ORDER BY o.date_key,o.order_id) purchase_rank
FROM fact_orders o JOIN amounts a ON o.order_id=a.order_id;
-- Fact at line grain with conformed dimension keys. Order/customer counts are distinct, not additive by product.
CREATE VIEW v_sales_lines AS
SELECT l.*,o.date_key,o.store_id,o.customer_id,o.campaign_id,o.purchase_rank,
 l.units_sold-l.units_returned net_units,l.gross_cents-l.discount_cents-l.refund_cents net_cents
FROM fact_order_lines l JOIN v_orders o ON l.order_id=o.order_id;
CREATE VIEW v_inventory AS
SELECT i.*,p.unit_cost_cents,i.opening_units*p.unit_cost_cents opening_cost_cents,
 i.closing_units*p.unit_cost_cents closing_cost_cents,
 CASE WHEN i.closing_units=0 THEN 1 ELSE 0 END stockout_flag
FROM fact_inventory_daily i JOIN dim_product p ON i.product_id=p.product_id;
-- Campaign × day spine, never join ads directly to order lines.
CREATE VIEW v_marketing_daily AS
WITH sales AS (
 SELECT date_key,campaign_id,COUNT(*) orders,SUM(net_cents) net_cents,SUM(net_cogs_cents) net_cogs_cents,
 SUM(CASE WHEN purchase_rank=1 THEN 1 ELSE 0 END) new_buyers
 FROM v_orders GROUP BY date_key,campaign_id
)
SELECT d.date_key,c.campaign_id,c.marketing_channel,c.campaign_name,c.is_paid,
 COALESCE(a.impressions,0) impressions,COALESCE(a.clicks,0) clicks,COALESCE(a.spend_cents,0) spend_cents,
 COALESCE(s.orders,0) orders,COALESCE(s.net_cents,0) net_cents,COALESCE(s.net_cogs_cents,0) net_cogs_cents,COALESCE(s.new_buyers,0) new_buyers
FROM dim_date d CROSS JOIN dim_campaign c LEFT JOIN fact_ads_daily a ON a.date_key=d.date_key AND a.campaign_id=c.campaign_id
LEFT JOIN sales s ON s.date_key=d.date_key AND s.campaign_id=c.campaign_id;
-- As-of all-observation RFM. Recency day 0 = last observed date. No customer lifetime claims.
CREATE VIEW v_customer_rfm AS
WITH r AS (
 SELECT customer_id,MIN(date_key) first_order,MAX(date_key) last_order,COUNT(*) frequency,SUM(net_cents) monetary_cents
 FROM v_orders GROUP BY customer_id
), scored AS (
 SELECT *,CAST(julianday('2026-11-30')-julianday(last_order) AS INTEGER) recency_days,
 NTILE(5) OVER(ORDER BY last_order,customer_id) r_score,
 NTILE(5) OVER(ORDER BY frequency,customer_id) f_score,
 NTILE(5) OVER(ORDER BY monetary_cents,customer_id) m_score FROM r
)
SELECT *,CASE WHEN r_score>=4 AND f_score>=4 AND m_score>=4 THEN 'Champions'
 WHEN r_score<=2 AND f_score>=4 THEN 'At risk'
 WHEN r_score>=4 AND f_score<=2 THEN 'Recent low frequency'
 ELSE 'Other' END segment FROM scored;
