import numpy as np
import pandas as pd


def text(series):
    return series.astype('string').str.strip().replace('', pd.NA)


def detect_outliers(series):
    """Return IQR flags and limits. Unusual observations are not automatically wrong."""
    numbers = pd.to_numeric(series, errors='coerce')
    valid = numbers.dropna().astype(float)
    if valid.empty:
        return pd.Series(False, index=series.index), np.nan, np.nan
    q1, q3 = np.percentile(valid, [25, 75])
    iqr = q3 - q1
    low, high = q1 - 1.5*iqr, q3 + 1.5*iqr
    return ((numbers < low) | (numbers > high)).fillna(False).astype(bool), low, high


def _partition(raw, key, normalized, checks):
    """Assign one rejection reason per row, in priority order; retain source row number."""
    reasons = pd.Series('', index=raw.index, dtype='string')
    def flag(mask, reason):
        reasons.loc[mask.fillna(False) & reasons.eq('')] = reason
    flag(raw.duplicated(), 'exact_duplicate')
    flag(normalized[key].isna(), 'missing_primary_key')
    # After exact duplicates, quarantine all conflicting versions of a key.
    remaining = normalized.loc[reasons.eq('')]
    conflicts = remaining[key].duplicated(keep=False) & remaining[key].notna()
    flag(pd.Series(raw.index.isin(remaining.index[conflicts]), index=raw.index), 'conflicting_primary_key')
    for mask, reason in checks:
        flag(mask, reason)
    accepted = normalized.loc[reasons.eq('')].copy()
    rejected = raw.loc[reasons.ne('')].copy()
    rejected.insert(0, 'source_row', rejected.index + 2)  # CSV header is line 1
    rejected['reason'] = reasons.loc[rejected.index]
    return accepted, rejected.reset_index(drop=True)


def clean_customers(raw):
    df = raw.copy()
    df['customer_id'] = text(df['customer_id']).str.upper()
    df['name'] = text(df['name']).str.title().fillna('Unknown')
    df['city'] = text(df['city']).str.title().fillna('Unknown')
    age = pd.to_numeric(df['age'], errors='coerce')
    # No invented ages: missing/invalid ages remain null.
    df['age'] = age.where(age.between(18, 100) & (age % 1 == 0)).astype('Int64')
    return _partition(raw, 'customer_id', df, [
        (~df.customer_id.str.fullmatch(r'C\d+', na=False), 'invalid_customer_id')])


def clean_products(raw):
    df = raw.copy()
    df['product_id'] = text(df['product_id']).str.upper()
    df['product_name'] = text(df['product_name']).str.title().fillna('Unknown')
    df['category'] = text(df['category']).str.title().fillna('Unknown')
    price = pd.to_numeric(text(df['price']).str.replace(r'[₹,]', '', regex=True), errors='coerce')
    df['price'] = price.astype('Float64')
    return _partition(raw, 'product_id', df, [
        (~df.product_id.str.fullmatch(r'P\d+', na=False), 'invalid_product_id'),
        (price.isna() | ~np.isfinite(price) | (price <= 0), 'missing_or_invalid_price'),
    ])


def clean_orders(raw):
    df = raw.copy()
    for column in ['order_id','customer_id','product_id']:
        df[column] = text(df[column]).str.upper()
    quantity = pd.to_numeric(text(df['quantity']), errors='coerce')
    valid_qty = quantity.notna() & np.isfinite(quantity) & (quantity > 0) & (quantity % 1 == 0) & (quantity <= 2147483647)
    df['quantity'] = quantity.where(valid_qty).astype('Int64')
    raw_date = text(df['order_date'])
    iso = pd.to_datetime(raw_date, format='%Y-%m-%d', errors='coerce')
    dmy = pd.to_datetime(raw_date, format='%d/%m/%Y', errors='coerce')
    df['order_date'] = iso.fillna(dmy)
    return _partition(raw, 'order_id', df, [
        (~df.order_id.str.fullmatch(r'O\d+', na=False), 'invalid_order_id'),
        (df.customer_id.isna() | df.product_id.isna(), 'missing_foreign_key'),
        (~valid_qty, 'missing_or_invalid_quantity'),
        (df.order_date.isna(), 'missing_or_invalid_date'),
    ])
