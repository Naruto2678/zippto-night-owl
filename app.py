import streamlit as st, pandas as pd, numpy as np, plotly.express as px
st.set_page_config(page_title="Zippto Night Owl",layout="wide")
@st.cache_data
def load():
    d=pd.read_parquet('data/clean.parquet'); c=pd.read_csv('data/store_cost.csv').set_index('city').cost
    n=d.post&(d.period=='night'); per=c/d[n].groupby('city').size()
    d['cm']=d.cm_var-np.where(n,d.city.map(per),0); return d
d=load(); st.title("Zippto Night Owl")
if st.sidebar.checkbox("Since launch only (28 Sep)",value=True): d=d[d.post]
for col,label in [('city','City'),('band','Hour band'),('week','Week'),('grp','Experiment group')]:
    s=st.sidebar.multiselect(label,sorted(d[col].dropna().unique()))
    if s: d=d[d[col].isin(s)]
if d.empty: st.stop()
rep=(d.groupby('customer_id').size()>=2).mean()
for c,(k,v) in zip(st.columns(6),[("Orders",f"{len(d):,}"),("GMV",f"₹{d.gmv.sum()/1e7:.2f} Cr"),("AOV",f"₹{d.gmv.mean():.0f}"),("Margin/order",f"₹{d.cm.mean():.1f}"),("Repeat rate",f"{rep:.1%}"),("On-time",f"{d.on_time.mean():.1%}")]): c.metric(k,v)
m=st.selectbox("Trend metric",["orders","gmv","aov","cm","on_time","repeat"])
def agg(k):
    g=d.groupby(k); r=g.agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),cm=('cm','mean'),on_time=('on_time','mean'))
    r['repeat']=d.groupby(k+['customer_id']).size().ge(2).groupby(level=list(range(len(k)))).mean(); return r.reset_index()
st.plotly_chart(px.line(agg(['week','period']),x='week',y=m,color='period'),use_container_width=True)
st.subheader("Drill down")
city=st.selectbox("City → stores and hour bands",sorted(d.city.unique()))
d=d[d.city==city]; st.dataframe(agg(['store_id','band']),use_container_width=True,hide_index=True)
