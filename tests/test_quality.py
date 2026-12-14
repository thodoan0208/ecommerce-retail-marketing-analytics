import unittest,sqlite3
from src.pipeline import build,export
class Quality(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.c=build()
    @classmethod
    def tearDownClass(cls): cls.c.close()
    def q(self,s): return self.c.execute(s).fetchone()[0]
    def test_fk(self): self.assertEqual(self.c.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_complete_inventory_spine(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_inventory_daily'),self.q('SELECT COUNT(*) FROM dim_date')*self.q('SELECT COUNT(*) FROM dim_store')*self.q('SELECT COUNT(*) FROM dim_product'))
    def test_stock_balance(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_inventory_daily WHERE closing_units!=opening_units+receipt_units-sold_units+returned_units OR closing_units<0'),0)
    def test_inventory_continuity(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM (SELECT opening_units,LAG(closing_units) OVER(PARTITION BY store_id,product_id ORDER BY date_key) previous_close FROM fact_inventory_daily) WHERE previous_close IS NOT NULL AND previous_close!=opening_units'),0)
    def test_sales_stock_reconciliation(self):
        self.assertEqual(self.q('''WITH sales AS(SELECT date_key,store_id,product_id,SUM(units_sold) sold,SUM(units_returned) returned FROM v_sales_lines GROUP BY date_key,store_id,product_id)
        SELECT COUNT(*) FROM fact_inventory_daily i LEFT JOIN sales s USING(date_key,store_id,product_id) WHERE i.sold_units!=COALESCE(s.sold,0) OR i.returned_units!=COALESCE(s.returned,0)'''),0)
    def test_sales_stock_key(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM v_sales_lines s LEFT JOIN fact_inventory_daily i USING(date_key,store_id,product_id) WHERE i.product_id IS NULL'),0)
    def test_gross_sales(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_order_lines l JOIN dim_product p USING(product_id) WHERE gross_cents!=units_sold*list_price_cents'),0)
    def test_net_cogs(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_order_lines l JOIN dim_product p USING(product_id) WHERE net_cogs_cents!=(units_sold-units_returned)*unit_cost_cents'),0)
    def test_refund(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_order_lines WHERE refund_cents*units_sold!=(gross_cents-discount_cents)*units_returned OR gross_cents-discount_cents-refund_cents<0'),0)
    def test_nonempty_orders(self): self.assertEqual(self.q('SELECT COUNT(*) FROM fact_orders'),self.q('SELECT COUNT(*) FROM v_orders'))
    def test_order_reconciliation(self): self.assertEqual(self.q('SELECT SUM(orders) FROM v_marketing_daily'),self.q('SELECT COUNT(*) FROM fact_orders'))
    def test_revenue_reconciliation(self):
        self.assertEqual(self.q('SELECT SUM(net_cents) FROM v_marketing_daily'),self.q('SELECT SUM(net_cents) FROM v_sales_lines'))
    def test_cogs_reconciliation(self): self.assertEqual(self.q('SELECT SUM(net_cogs_cents) FROM v_marketing_daily'),self.q('SELECT SUM(net_cogs_cents) FROM fact_order_lines'))
    def test_spend_reconciliation(self): self.assertEqual(self.q('SELECT SUM(spend_cents) FROM fact_ads_daily'),self.q('SELECT SUM(spend_cents) FROM v_marketing_daily'))
    def test_new_buyers(self): self.assertEqual(self.q('SELECT SUM(new_buyers) FROM v_marketing_daily'),self.q('SELECT COUNT(DISTINCT customer_id) FROM fact_orders'))
    def test_ad_spine(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_ads_daily'),self.q('SELECT COUNT(*) FROM dim_date')*4)
        self.assertEqual(self.q('SELECT COUNT(*) FROM v_marketing_daily WHERE is_paid=0 AND spend_cents!=0'),0)
    def test_online_attribution(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM fact_orders o JOIN dim_store s USING(store_id) WHERE (sales_channel='Online' AND campaign_id=61) OR (sales_channel='In-store' AND campaign_id!=61)"),0)
    def test_rfm_reconciliation(self):
        self.assertEqual(self.q('SELECT SUM(frequency) FROM v_customer_rfm'),self.q('SELECT COUNT(*) FROM fact_orders'))
        self.assertEqual(self.q('SELECT SUM(monetary_cents) FROM v_customer_rfm'),self.q('SELECT SUM(net_cents) FROM v_orders'))
    def test_duplicate_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError): self.c.execute('INSERT INTO fact_inventory_daily SELECT * FROM fact_inventory_daily LIMIT 1')
        self.c.rollback()
    def test_analytical_queries(self): export(self.c)
if __name__=='__main__': unittest.main()
