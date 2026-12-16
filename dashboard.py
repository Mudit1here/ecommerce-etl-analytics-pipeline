from pathlib import Path
import pandas as pd
import streamlit as st

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='E-commerce Sales Analytics',layout='wide')
st.title('E-commerce Sales Analytics')
st.caption('Synthetic data | Revenue excludes orders with invalid transaction data or unmatched keys.')
path=ROOT/'data'/'processed_files'/'final_sales_data.csv'
if not path.exists():
    st.error('Run python main.py first.'); st.stop()
sales=pd.read_csv(path,parse_dates=['order_date'])
with st.sidebar:
    st.header('Filters')
    cities=st.multiselect('Cities',sorted(sales.city.unique()),default=sorted(sales.city.unique()))
    categories=st.multiselect('Categories',sorted(sales.category.unique()),default=sorted(sales.category.unique()))
    months=st.multiselect('Months',sorted(sales.order_month.unique()),default=sorted(sales.order_month.unique()))
    exclude=st.checkbox('Exclude IQR-flagged order quantities for sensitivity analysis')
f=sales[sales.city.isin(cities)&sales.category.isin(categories)&sales.order_month.isin(months)].copy()
if exclude: f=f[~f.quantity_iqr_flag]
if f.empty:
    st.warning('No orders for these filters.'); st.stop()
a,b,c,d=st.columns(4)
a.metric('Revenue',f'₹{f.total_amount.sum():,.0f}'); b.metric('Orders',f'{f.order_id.nunique():,}')
c.metric('Buyers',f'{f.customer_id.nunique():,}'); d.metric('Average order value',f'₹{f.total_amount.mean():,.0f}')
st.subheader('Monthly revenue'); st.line_chart(f.groupby('order_month').total_amount.sum().sort_index())
a,b=st.columns(2)
with a:
    st.subheader('Category revenue'); st.bar_chart(f.groupby('category').total_amount.sum())
with b:
    st.subheader('City revenue'); st.bar_chart(f.groupby('city').total_amount.sum())
st.subheader('Top products by units'); st.dataframe(f.groupby(['product_id','product_name']).quantity.sum().nlargest(10).reset_index(),use_container_width=True)
st.subheader('Data quality'); st.dataframe(pd.read_csv(ROOT/'reports'/'data_quality_summary.csv'),use_container_width=True)
st.download_button('Download filtered sales',f.to_csv(index=False),'filtered_sales.csv','text/csv')
