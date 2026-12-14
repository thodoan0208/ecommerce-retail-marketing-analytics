from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
ROOT=Path(__file__).resolve().parents[1]
BG='#F7F5F0'; INK='#203342'; TEAL='#167C80'; GOLD='#C8934B'; GREY='#5E727C'
def analyze():
    reports=ROOT/'reports'; raw=ROOT/'data/raw'; proc=ROOT/'data/processed'
    s=pd.read_csv(proc/'sales_lines.csv'); i=pd.read_csv(proc/'inventory.csv'); m=pd.read_csv(proc/'marketing_daily.csv')
    paid=m[m.is_paid.eq(1)]; daily=i.groupby('date_key').closing_cost_cents.sum()
    gross=s.gross_cents.sum()/100; net=s.net_cents.sum()/100; cogs=s.net_cogs_cents.sum()/100; profit=net-cogs
    stock_mean=daily.mean()/100; order_count=s.order_id.nunique(); spend=m.spend_cents.sum()/100
    comp=pd.read_csv(reports/'comparable_ytd.csv').set_index('year')
    k=dict(gross_sales_usd=gross,discounts_usd=s.discount_cents.sum()/100,refunds_usd=s.refund_cents.sum()/100,net_revenue_usd=net,
           net_cogs_usd=cogs,gross_profit_usd=profit,gross_margin_pct=100*profit/net,orders=order_count,buyers=s.customer_id.nunique(),
           aov_usd=net/order_count,net_units=int(s.net_units.sum()),avg_inventory_cost_usd=stock_mean,closing_stock_cost_usd=daily.iloc[-1]/100,
           sell_through_pct=100*s.net_units.sum()/(i.loc[i.date_key==i.date_key.min(),'opening_units'].sum()+i.receipt_units.sum()),
           ros_units_week=s.net_units.sum()*7/i.date_key.nunique(),stock_turn_period=cogs/stock_mean,gmroi_period=profit/stock_mean,
           stockout_pct=100*i.stockout_flag.mean(),unfulfilled_units=int(i.unfulfilled_units.sum()),
           media_spend_usd=spend,paid_roas=paid.net_cents.sum()/paid.spend_cents.sum(),paid_media_cac_usd=paid.spend_cents.sum()/100/paid.new_buyers.sum(),
           contribution_proxy_usd=profit-spend,ytd_yoy_pct=100*(comp.loc[2026,'revenue_usd']/comp.loc[2025,'revenue_usd']-1))
    pd.DataFrame([k]).to_csv(reports/'executive_kpis.csv',index=False)
    monthly=pd.read_csv(reports/'monthly_sales.csv'); cat=pd.read_csv(reports/'category_sales.csv'); channel=pd.read_csv(reports/'sales_channel.csv'); sku=pd.read_csv(reports/'product_performance.csv'); campaign=pd.read_csv(reports/'campaign_scorecard.csv'); rfm=pd.read_csv(reports/'customer_segments.csv')
    def base(title,subtitle,cards):
        fig=plt.figure(figsize=(16,9),facecolor=BG)
        fig.text(.055,.94,title,fontsize=25,weight='bold',color=INK)
        fig.text(.055,.902,subtitle,fontsize=11,color=GREY)
        for n,(label,value) in enumerate(cards):
            x=.055+n*.182
            fig.text(x,.831,label,fontsize=10,color=GREY)
            fig.text(x,.777,value,fontsize=24,weight='bold',color=INK)
        return fig,fig.add_gridspec(2,2,left=.115,right=.95,bottom=.105,top=.71,wspace=.40,hspace=.55)
    def stylize(ax,title,axis='y'):
        ax.set_facecolor(BG); ax.set_title(title,loc='left',weight='bold',fontsize=13,color=INK)
        ax.spines[['top','right','left']].set_visible(False); ax.spines['bottom'].set_color('#CCD3D2')
        ax.tick_params(length=0,labelsize=9); ax.grid(axis=axis,alpha=.17); ax.set_axisbelow(True)
    fmt=lambda value:f'${value/1e6:,.2f}M'
    fig,gs=base('Fashion retail | Commercial overview','SYNTHETIC OMNICHANNEL RETAIL  •  JAN 2025–NOV 2026  •  USD',
      [('NET REVENUE',fmt(net)),('GROSS PROFIT',fmt(profit)),('GROSS MARGIN',f'{k["gross_margin_pct"]:.1f}%'),('ORDERS',f'{order_count:,}'),('AOV',f'${k["aov_usd"]:.2f}')])
    ax=fig.add_subplot(gs[0,0]); x=pd.to_datetime(monthly.year_month); ax.plot(x,monthly.net_revenue_usd/1000,color=TEAL,lw=2.3); ax.plot(x,monthly.gross_profit_usd/1000,color=GOLD,lw=2,label='Gross profit')
    ax.lines[0].set_label('Net revenue'); ax.legend(frameon=False,fontsize=9); ax.set_ylabel('USD thousands'); stylize(ax,'Monthly revenue & gross profit')
    import matplotlib.dates as md
    ax.xaxis.set_major_locator(md.MonthLocator(interval=4)); ax.xaxis.set_major_formatter(md.DateFormatter('%b %y'))
    ax=fig.add_subplot(gs[0,1]); q=cat.sort_values('revenue_usd'); ax.barh(q.category,q.revenue_usd/1e6,color=TEAL); ax.set_xlabel('USD millions'); stylize(ax,'Revenue by product category','x')
    ax=fig.add_subplot(gs[1,0]); ax.barh(channel.sales_channel,channel.revenue_usd/1e6,color=[TEAL,GOLD]); ax.set_xlabel('USD millions'); stylize(ax,'Revenue by sales channel','x')
    for n,v in enumerate(channel.revenue_usd): ax.text(v/1e6+.04,n,fmt(v),va='center',fontsize=10)
    ax.set_xlim(0,channel.revenue_usd.max()/1e6*1.22)
    ax=fig.add_subplot(gs[1,1]); ax.bar(['Jan–Nov 2025','Jan–Nov 2026'],comp.revenue_usd/1e6,color=[GOLD,TEAL]); ax.set_ylabel('USD millions'); ax.set_ylim(0,comp.revenue_usd.max()/1e6*1.22)
    for n,v in enumerate(comp.revenue_usd): ax.text(n,v/1e6+.08,fmt(v),ha='center',weight='bold')
    stylize(ax,f'Comparable YTD growth  +{k["ytd_yoy_pct"]:.1f}%')
    fig.text(.055,.03,'Gross profit excludes overhead and marketing. All figures are deterministic synthetic output; not actual company performance.',fontsize=10,color=GREY)
    fig.savefig(ROOT/'assets/dashboard_overview.png',dpi=150,bbox_inches='tight'); plt.close(fig)
    fig,gs=base('Retail intelligence | Inventory & growth','SYNTHETIC DATA  •  FULL 699-DAY PERIOD  •  TURN AND GMROI NOT ANNUALIZED',
      [('CLOSING STOCK COST',f'${k["closing_stock_cost_usd"]/1000:,.1f}k'),('SELL-THROUGH',f'{k["sell_through_pct"]:.1f}%'),('STOCK TURN',f'{k["stock_turn_period"]:.2f}x'),('GMROI',f'{k["gmroi_period"]:.2f}x'),('PAID ROAS',f'{k["paid_roas"]:.2f}x')])
    ax=fig.add_subplot(gs[0,0]); ax.scatter(sku.sell_through_pct,sku.gmroi_period,c=np.where(sku.unfulfilled_units>0,GOLD,TEAL),s=45,alpha=.85); ax.set_xlabel('Sell-through %'); ax.set_ylabel('Period GMROI'); stylize(ax,'SKU productivity | gold = unfulfilled units')
    ax=fig.add_subplot(gs[0,1]); q=sku.nlargest(7,'unfulfilled_units').sort_values('unfulfilled_units'); ax.barh(q.sku,q.unfulfilled_units,color=GOLD); ax.set_xlabel('Attempted units unavailable'); stylize(ax,'Top unfulfilled SKU demand','x')
    ax=fig.add_subplot(gs[1,0]); q=campaign[campaign.spend_usd>0].sort_values('roas'); labels=q.marketing_channel+' / '+q.campaign_name; ax.barh(labels,q.roas,color=TEAL); ax.set_xlabel('Paid attributed ROAS (x)'); stylize(ax,'Paid media efficiency','x')
    ax=fig.add_subplot(gs[1,1]); q=rfm.sort_values('revenue_usd'); ax.barh(q.segment,q.customers,color=TEAL); ax.set_xlabel('Observed buyers'); stylize(ax,'RFM customer segments','x')
    fig.text(.055,.03,'Inventory value uses last-day snapshot / daily-average denominators. Attributed ROAS is non-causal; RFM is descriptive.',fontsize=10,color=GREY)
    fig.savefig(ROOT/'assets/dashboard_inventory_growth.png',dpi=150,bbox_inches='tight'); plt.close(fig)
    return k
if __name__=='__main__': print(analyze())
