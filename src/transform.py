import numpy as np
import pandas as pd
from .clean import detect_outliers


def validate_relationships(customers, products, orders):
    """Reject orders whose keys have no valid dimension record."""
    customer_ok = orders.customer_id.isin(customers.customer_id)
    product_ok = orders.product_id.isin(products.product_id)
    valid = customer_ok & product_ok
    rejected = orders.loc[~valid].copy()
    rejected.insert(0, 'source_row', rejected.index + 2)
    rejected['reason'] = np.select(
        [~customer_ok.loc[~valid], ~product_ok.loc[~valid]],
        ['unmatched_customer', 'unmatched_or_invalid_product'], default='unknown')
    return orders.loc[valid].copy(), rejected


def merge_datasets(customers, products, orders):
    return (orders.merge(customers, on='customer_id', how='left', validate='many_to_one')
                  .merge(products, on='product_id', how='left', validate='many_to_one'))


def create_features(sales):
    sales = sales.copy()
    sales['total_amount'] = (sales.price * sales.quantity).round(2)
    sales['order_month'] = sales.order_date.dt.to_period('M').astype(str)
    sales['day_of_week'] = sales.order_date.dt.day_name()
    sales['is_weekend'] = sales.order_date.dt.dayofweek >= 5
    sales['age_group'] = pd.cut(sales.age.astype(float), [17,25,35,45,60,100], labels=['18-25','26-35','36-45','46-60','61+']).astype('string').fillna('Unknown')
    sales['order_size'] = np.select([sales.quantity <= 2, sales.quantity <= 5], ['Small','Medium'], default='Large')
    sales['quantity_iqr_flag'], _, _ = detect_outliers(sales.quantity)
    return sales
