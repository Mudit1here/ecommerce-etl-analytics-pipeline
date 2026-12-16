from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw_files'
SCHEMAS = {
    'customers': ['customer_id', 'name', 'city', 'age'],
    'products': ['product_id', 'product_name', 'category', 'price'],
    'orders': ['order_id', 'customer_id', 'product_id', 'quantity', 'order_date'],
}

def extract_data(raw_dir=RAW):
    """Read raw columns as strings so invalid values can be inspected safely."""
    datasets = []
    for name, columns in SCHEMAS.items():
        path = Path(raw_dir) / f'{name}.csv'
        df = pd.read_csv(path, dtype='string')
        if set(df.columns) != set(columns):
            raise ValueError(f'{path.name}: unexpected columns {list(df.columns)}')
        datasets.append(df[columns])
    return tuple(datasets)
