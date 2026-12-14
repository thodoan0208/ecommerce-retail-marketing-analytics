from pathlib import Path
import sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
TABLES=['dim_date','dim_store','dim_product','dim_customer','dim_campaign','fact_orders','fact_order_lines','fact_inventory_daily','fact_ads_daily']
VIEWS=['v_sales_lines','v_inventory','v_marketing_daily','v_customer_rfm']
REPORTS=['monthly_sales','sales_channel','product_performance','inventory_monthly','campaign_scorecard','customer_segments','comparable_ytd','category_sales']
def build():
    con=sqlite3.connect(':memory:')
    con.executescript((ROOT/'sql/01_schema.sql').read_text())
    for name in TABLES:
        d=pd.read_csv(ROOT/f'data/raw/{name}.csv')
        con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' for _ in d.columns)})",d.itertuples(index=False,name=None))
    con.executescript((ROOT/'sql/02_views.sql').read_text()); con.commit()
    return con
def export(con):
    for v in VIEWS: pd.read_sql_query(f'SELECT * FROM {v}',con).to_csv(ROOT/f'data/processed/{v[2:]}.csv',index=False)
    queries=[q.strip() for q in (ROOT/'sql/03_analysis.sql').read_text().split(';') if q.strip()]
    assert len(queries)==len(REPORTS),(len(queries),len(REPORTS))
    for name,q in zip(REPORTS,queries): pd.read_sql_query(q,con).to_csv(ROOT/f'reports/{name}.csv',index=False)
if __name__=='__main__':
    with build() as con: export(con)
