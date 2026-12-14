# Warehouse data dictionary
| Table | Key/grain | Fields |
|---|---|---|
| dim_date | date_key | year, month_num, year_month, weekday (ISO 1–7) |
| dim_store | store_id | store_name, sales_channel (Online/In-store), country, city |
| dim_product | product_id | sku, name, category, subcategory, color, size, list_price_cents, unit_cost_cents |
| dim_customer | customer_id | region, age_band; fictional |
| dim_campaign | campaign_id | marketing_channel, campaign_name, channel_type, is_paid |
| fact_orders | order_id | date_key, store_id, customer_id, campaign_id (single assigned campaign) |
| fact_order_lines | line_id; unique order_id/product_id | units_sold, units_returned, gross_cents, discount_cents, refund_cents, net_cogs_cents |
| fact_inventory_daily | date + store + product | opening_units, receipt_units, sold_units, returned_units, closing_units, unfulfilled_units (attempted units not in stock) |
| fact_ads_daily | date + campaign | impressions, clicks, spend_cents; paid only |
| v_orders | order_id | line amounts aggregated prior to joining; purchase_rank within customer |
| sales_lines.csv | line_id | line facts + order/date/store/customer/campaign keys, purchase_rank, net_units, net_cents |
| inventory.csv | date + store + product | inventory fact + fixed unit cost, opening/closing valuation, stockout_flag |
| marketing_daily.csv | date + campaign | complete spine + ads, attributed orders/net revenue/net COGS, first observed buyers |
| customer_rfm.csv | customer_id with order | first_order, last_order, frequency, monetary_cents, recency_days, scores, segment |

All amounts are integer USD cents. Net COGS reverses same-day returned quantity at fixed standard cost. Product list price and standard cost are constant across dates. Synthetic data does not use actual company records. Date dimension is complete; every SKU/store has a daily snapshot. Ads have no store/product/customer grain. Orders count placed transactions even when all lines returned. Customer first order is first observed, not verified true first purchase. Acquisition channel and sales channel differ (paid campaigns only attributed to online sales in this scenario).
