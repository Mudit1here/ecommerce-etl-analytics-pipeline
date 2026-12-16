import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def calculate_kpis(sales):
    revenue = float(sales.total_amount.sum())
    orders = int(sales.order_id.nunique())
    return {'total_revenue_inr': round(revenue, 2), 'valid_orders': orders,
            'unique_buyers': int(sales.customer_id.nunique()), 'units_sold': int(sales.quantity.sum()),
            'average_order_value_inr': round(revenue / orders, 2) if orders else 0,
            'median_order_value_inr': float(np.median(sales.total_amount.astype(float))) if orders else 0,
            'quantity_iqr_flagged_orders': int(sales.quantity_iqr_flag.sum()),
            'revenue_excluding_flagged_inr': round(float(sales.loc[~sales.quantity_iqr_flag, 'total_amount'].sum()), 2)}


def generate_reports(sales, products, reports):
    reports.mkdir(parents=True, exist_ok=True)
    kpis = calculate_kpis(sales)
    pd.DataFrame([kpis]).to_csv(reports/'sales_summary.csv', index=False)
    product = sales.groupby('product_id').agg(units_sold=('quantity','sum'), revenue=('total_amount','sum'), orders=('order_id','nunique')).reset_index()
    product = products[['product_id','product_name','category']].merge(product, on='product_id', how='left', validate='one_to_one').fillna({'units_sold':0,'revenue':0,'orders':0})
    product.sort_values('revenue', ascending=False).to_csv(reports/'product_analysis.csv', index=False)
    category = sales.groupby('category', as_index=False).agg(revenue=('total_amount','sum'), units=('quantity','sum')).sort_values('revenue', ascending=False)
    city = sales.groupby('city', as_index=False).agg(revenue=('total_amount','sum'), orders=('order_id','nunique')).sort_values('revenue', ascending=False)
    customer = sales.groupby('customer_id', as_index=False).agg(revenue=('total_amount','sum'), orders=('order_id','nunique')).sort_values('revenue', ascending=False)
    monthly = sales.set_index('order_date').total_amount.resample('MS').sum().rename('revenue').to_frame()
    monthly['growth_pct'] = monthly.revenue.pct_change(fill_method=None).replace([np.inf,-np.inf], np.nan)*100
    monthly['three_month_avg'] = monthly.revenue.rolling(3,min_periods=1).mean()
    for name, df in [('category_revenue',category),('city_wise_sales',city),('customer_analysis',customer),('monthly_revenue',monthly.reset_index())]:
        df.to_csv(reports/f'{name}.csv',index=False)
    pd.pivot_table(sales, values='total_amount', index='city', columns='category', aggfunc='sum', fill_value=0).to_csv(reports/'city_category_pivot.csv')
    pd.crosstab(sales.age_group,sales.category).to_csv(reports/'age_category_crosstab.csv')
    return kpis, monthly, category, city, product


def generate_charts(monthly, category, city, product, sales, directory):
    directory.mkdir(parents=True, exist_ok=True)
    def save(name, title, ylabel):
        plt.title(title); plt.ylabel(ylabel); plt.tight_layout()
        plt.savefig(directory/f'{name}.png', dpi=140); plt.close()
    plt.figure(figsize=(9,4)); plt.plot(monthly.index, monthly.revenue.astype(float), marker='o'); plt.xticks(rotation=35)
    save('monthly_revenue','Monthly sales revenue (synthetic data)','Revenue (INR)')
    plt.figure(figsize=(9,4)); plt.bar(category.category,category.revenue.astype(float)); plt.xticks(rotation=35,ha='right')
    save('category_revenue','Revenue by product category','Revenue (INR)')
    top = city.head(10).sort_values('revenue'); plt.figure(figsize=(8,5)); plt.barh(top.city,top.revenue.astype(float)); plt.xlabel('Revenue (INR)')
    save('city_revenue','Top cities by revenue','City')
    top = product.nlargest(10,'units_sold').sort_values('units_sold'); plt.figure(figsize=(8,5)); plt.barh(top.product_name,top.units_sold.astype(float)); plt.xlabel('Units sold')
    save('top_products','Top products by units sold','Product')
    plt.figure(figsize=(8,4)); plt.hist(sales.total_amount.astype(float),bins=40); plt.xlabel('Order amount (INR)')
    save('order_value_distribution','Order value distribution (all valid orders)','Frequency')
