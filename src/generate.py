"""Fictional omnichannel fashion store. All monetary fields are integer USD cents."""
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import date,timedelta
ROOT=Path(__file__).resolve().parents[1]
START=date(2025,1,1); END=date(2026,11,30)
CATEGORIES=['Dresses','Tops','Denim','Outerwear','Accessories']
STORES=[(1,'Online warehouse','Online','Vietnam','HCMC'),(2,'District 1','In-store','Vietnam','HCMC'),(3,'District 7','In-store','Vietnam','HCMC'),(4,'Hanoi flagship','In-store','Vietnam','Hanoi')]
CAMPAIGNS=[(11,'Google Ads','Search','Paid',1),(21,'Meta Ads','Prospecting','Paid',1),(22,'Meta Ads','Retargeting','Paid',1),(31,'TikTok Ads','Video','Paid',1),(41,'Email','CRM','Owned',0),(51,'Organic','Direct','Organic',0),(61,'Walk-in','Store traffic','Offline',0)]
def generate(seed=42):
    rng=np.random.default_rng(seed)
    days=[START+timedelta(days=i) for i in range((END-START).days+1)]
    products=[]; weights=[]
    for i in range(60):
        cat=CATEGORIES[i//12]; sub={'Dresses':'Midi / Mini','Tops':'Shirts / Knit','Denim':'Jeans / Skirts','Outerwear':'Blazer / Jacket','Accessories':'Bags / Belts'}[cat].split(' / ')[i%2]
        price=int(rng.integers(2800,12500)//100*100)
        cost=int(round(price*rng.uniform(.33,.55)))
        popularity=float(rng.lognormal(0,.65)); weights.append(popularity)
        products.append((i+1,f'SKU-{i+1:03d}',f'{sub} {i+1:02d}',cat,sub,['Black','Ivory','Blue','Tan'][i%4],['S','M','L'][i%3] if cat!='Accessories' else 'One size',price,cost))
    customers=[(i,str(rng.choice(['HCMC','Hanoi','Other'])),str(rng.choice(['18–24','25–34','35–44','45+']))) for i in range(1,12001)]
    weights=np.asarray(weights); weights/=weights.sum()
    stock=rng.integers(7,35,size=(4,60)); buyers=[]; seen=set(); order_id=line_id=0
    orders=[]; lines=[]; inventory=[]; ads=[]
    for d in days:
        day=d.isoformat(); growth=1.16 if d.year==2026 else 1.0
        season=1.4 if d.month in (11,12) else (1.18 if d.month in (1,2) else 1)
        weekend=1.2 if d.weekday()>=5 else 1
        openings=stock.copy(); receipts=np.zeros_like(stock); sold=np.zeros_like(stock); returned=np.zeros_like(stock); lost=np.zeros_like(stock)
        # every week reorder to target; deliberately conservative replenishment for selected high-demand SKUs
        if d.weekday()==0:
            for st in range(4):
                for p in range(60):
                    target=int((14+weights[p]*450)*(1.45 if st==0 else 1)*season)
                    if p%11==0: target=max(4,target//4)
                    if weights[p]<.007: target+=14 # long-tail overstock
                    if stock[st,p]<target*.55:
                        receipts[st,p]=max(0,target-stock[st,p]); stock[st,p]+=receipts[st,p]
        for cid,_,_,_,paid in CAMPAIGNS:
            if paid:
                base={11:9000,21:12500,22:5000,31:17000}[cid]
                imp=int(base*growth*season*rng.uniform(.8,1.2))
                clicks=int(rng.binomial(imp,{11:.045,21:.023,22:.040,31:.016}[cid]))
                spend=int(round(clicks*{11:39,21:30,22:35,31:24}[cid]*rng.uniform(.9,1.1)))
                ads.append((day,cid,imp,clicks,spend))
        for st in range(4):
            attempts=int(rng.poisson([35,17,13,15][st]*growth*season*weekend))
            for _ in range(attempts):
                if st==0:
                    cid=int(rng.choice([11,21,22,31,41,51],p=[.23,.18,.15,.17,.10,.17]))
                else: cid=61
                # Returning buyer probability is higher in CRM/retargeting by design.
                rep=.70 if cid in (22,41) else .32
                cust=buyers[int(rng.integers(len(buyers)))] if buyers and rng.random()<rep else int(rng.integers(1,12001))
                basket=rng.choice(60,size=int(rng.choice([1,2,3],p=[.65,.28,.07])),replace=False,p=weights)
                successful=[]
                for p in basket:
                    qty=int(rng.choice([1,2],p=[.93,.07])); available=min(qty,stock[st,p])
                    lost[st,p]+=qty-available
                    if not available: continue
                    stock[st,p]-=available; sold[st,p]+=available
                    # returns are recognized and resellable on sale day, training simplification
                    ret=int(rng.binomial(available,.09 if st==0 else .035))
                    returned[st,p]+=ret; stock[st,p]+=ret
                    price=products[p][7]; cost=products[p][8]
                    rate=float(rng.choice([0,.1,.2,.35],p=[.20,.25,.30,.25] if d.month==11 else [.60,.23,.13,.04]))
                    gross=available*price; unit_disc=int(round(price*rate)); disc=unit_disc*available
                    refund=ret*(price-unit_disc); cogs=(available-ret)*cost
                    successful.append((p+1,available,ret,gross,disc,refund,cogs))
                if successful:
                    order_id+=1
                    orders.append((order_id,day,st+1,cust,cid))
                    if cust not in seen: seen.add(cust); buyers.append(cust)
                    for line in successful:
                        line_id+=1; lines.append((line_id,order_id,*line))
        for st in range(4):
            for p in range(60):
                inventory.append((day,st+1,p+1,int(openings[st,p]),int(receipts[st,p]),int(sold[st,p]),int(returned[st,p]),int(stock[st,p]),int(lost[st,p])))
    tables={
      'dim_date':([(d.isoformat(),d.year,d.month,d.strftime('%Y-%m'),int(d.strftime('%u'))) for d in days],['date_key','year','month_num','year_month','weekday']),
      'dim_store':(STORES,['store_id','store_name','sales_channel','country','city']),
      'dim_product':(products,['product_id','sku','product_name','category','subcategory','color','size','list_price_cents','unit_cost_cents']),
      'dim_customer':(customers,['customer_id','region','age_band']),
      'dim_campaign':(CAMPAIGNS,['campaign_id','marketing_channel','campaign_name','channel_type','is_paid']),
      'fact_orders':(orders,['order_id','date_key','store_id','customer_id','campaign_id']),
      'fact_order_lines':(lines,['line_id','order_id','product_id','units_sold','units_returned','gross_cents','discount_cents','refund_cents','net_cogs_cents']),
      'fact_inventory_daily':(inventory,['date_key','store_id','product_id','opening_units','receipt_units','sold_units','returned_units','closing_units','unfulfilled_units']),
      'fact_ads_daily':(ads,['date_key','campaign_id','impressions','clicks','spend_cents'])}
    for t,(rows,cols) in tables.items(): pd.DataFrame(rows,columns=cols).to_csv(ROOT/f'data/raw/{t}.csv',index=False)
    return {t:len(rows) for t,(rows,_) in tables.items()}
if __name__=='__main__': print(generate())
