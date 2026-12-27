import duckdb, re, pandas as pd, numpy as np
from scipy import stats
db=duckdb.connect(); db.execute(open('sql/clean.sql').read()); q=lambda s:db.sql(s).df()
out=['# Results\n## Cleaning row counts']
for t in ['raw','s2','s3','orders']: out.append(f"- {t}: {q(f'select count(*) n from {t}').n[0]}")
out.append(f"- non-canonical city rows: {q('''select count(*) n from raw where city not in ('Mumbai','Bengaluru','Gurugram','Hyderabad')''').n[0]}")
for part in re.split(r'(?=-- Q\d)',open('sql/questions.sql').read())[1:]:
    head,sql=part.split('\n',1)
    out.append(f"\n## {head[3:]}\n```\n{q(sql).to_string(index=False)}\n```\n```sql\n{sql.strip()}\n```")
def tab(title,df): out.append(f"\n## {title}\n```\n{df.round(4).to_string(index=False)}\n```")
o=q('select * from orders'); p=o[o.post].copy()
nstore=q('select sum(cost) c from store_cost').c[0]; night=p.period=='night'
p['cm']=p.cm_var-np.where(night,nstore/night.sum(),0)
tab('CM by hour band (city-average store cost) ',p.groupby('band').cm.mean().reset_index())
tab('Night CM if refunds also deducted',pd.DataFrame({'cm':[p[night].cm.mean()-p[night].refund.mean()]}))
a=pd.read_csv('data/raw/experiment_assignment.csv').set_index('customer_id')
def users(d):
    g=d.groupby('customer_id')
    return g.size().reindex(a.index,fill_value=0), g.cm_var.sum().reindex(a.index,fill_value=0), g.gmv.sum().reindex(a.index,fill_value=0)
T=a.experiment_group=='free_delivery'
def cmp(name,x):
    t,c=x[T],x[~T]; d=t.mean()-c.mean(); se=np.sqrt(t.var()/len(t)+c.var()/len(c))
    return dict(metric=name,free=t.mean(),control=c.mean(),diff=d,lo=d-1.96*se,hi=d+1.96*se,p=stats.ttest_ind(t,c,equal_var=False).pvalue)
n,cm,gmv=users(p[night]); na,cma,_=users(p); nd=users(p[~night])[0]; pre=users(o[~o.post])[0]
rows=[cmp('night conversion',(n>0).astype(float)),cmp('night orders/user',n),cmp('night CM/user (ex store)',cm),cmp('all CM/user (ex store)',cma),cmp('all orders/user',na),cmp('day orders/user (bonus)',nd),cmp('PRE-launch orders/user (balance)',pre)]
for name,m in [('night AOV',n>0)]:
    r={}
    for k,mask in [('free',T&m),('control',~T&m)]:
        R=gmv[mask].sum()/n[mask].sum(); r[k]=(R,((gmv[mask]-R*n[mask]).var()/mask.sum())/n[mask].mean()**2)
    d=r['free'][0]-r['control'][0]; se=np.sqrt(r['free'][1]+r['control'][1])
    rows.append(dict(metric=name,free=r['free'][0],control=r['control'][0],diff=d,lo=d-1.96*se,hi=d+1.96*se,p=2*stats.norm.sf(abs(d/se))))
tab('Experiment (95% CI)',pd.DataFrame(rows))
out.append(f"\nSample ratio test p={stats.chisquare([T.sum(),(~T).sum()]).pvalue:.3f}; free={T.sum()}, control={(~T).sum()}")
c=pd.read_csv('data/raw/customers.csv').set_index('customer_id').reindex(a.index)
out.append(f"City balance p={stats.chi2_contingency(pd.crosstab(c.city,T))[1]:.3f}")
w=[]
for i,(wk,g) in enumerate(p[night].groupby('week'),1):
    r=cmp(str(i),users(g)[0]); w.append(dict(week=i,lift_pct=100*r['diff']/r['control'],lo=100*r['lo']/r['control'],hi=100*r['hi']/r['control']))
tab('Weekly night-order lift % (novelty)',pd.DataFrame(w))
day=p[night].groupby(p[night].ts.dt.normalize()).size()
def fc(h,k): 
    base=h[-28:].groupby(h[-28:].index.dayofweek).mean(); idx=pd.date_range(h.index[-1]+pd.Timedelta('1D'),periods=k)
    return pd.Series(base.reindex(idx.dayofweek).values,index=idx)
mape=(abs(fc(day[:-14],14)-day[-14:])/day[-14:]).mean()*100
f=fc(day,28); tab(f'4-week night forecast, weekly totals (14-day backtest MAPE {mape:.1f}%)',f.resample('7D').sum().reset_index(name='orders'))
open('reports/results.md','w').write('\n'.join(out))
o.drop(columns=['order_id']).to_parquet('data/clean.parquet'); q('select * from store_cost').to_csv('data/store_cost.csv',index=False)
