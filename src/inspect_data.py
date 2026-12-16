import pandas as pd


def inspect_dataset(df, dataset_name):
    """One row per column; inspection does not modify the input."""
    key = {'customers':'customer_id', 'products':'product_id', 'orders':'order_id'}[dataset_name]
    return pd.DataFrame({
        'dataset': dataset_name,
        'column': df.columns,
        'rows': len(df),
        'dtype': df.dtypes.astype(str).values,
        'missing_count': df.isna().sum().values,
        'missing_pct': (df.isna().mean()*100).round(2).values,
        'unique_non_null': df.nunique().values,
        'exact_duplicate_rows_in_dataset': int(df.duplicated().sum()),
        'duplicate_key_rows_in_dataset': int(df[key].duplicated().sum()),
    })
