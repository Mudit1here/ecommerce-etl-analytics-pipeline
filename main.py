import argparse
import logging
from pathlib import Path
import pandas as pd
from src.extract import extract_data, ROOT, RAW
from src.inspect_data import inspect_dataset
from src.clean import clean_customers, clean_products, clean_orders, detect_outliers
from src.transform import validate_relationships, merge_datasets, create_features
from src.analysis import generate_reports, generate_charts


def run_pipeline(raw_dir=RAW, output_root=ROOT, database_url=None):
    output_root = Path(output_root)
    processed = output_root/'data'/'processed_files'
    reports = output_root/'reports'
    processed.mkdir(parents=True, exist_ok=True); reports.mkdir(parents=True, exist_ok=True)
    raw = extract_data(raw_dir)
    names = ['customers','products','orders']
    pd.concat([inspect_dataset(df, name) for df,name in zip(raw,names)], ignore_index=True).to_csv(reports/'initial_data_quality_report.csv',index=False)
    customers, bad_c = clean_customers(raw[0])
    products, bad_p = clean_products(raw[1])
    orders, bad_o = clean_orders(raw[2])
    orders, bad_fk = validate_relationships(customers, products, orders)
    sales = create_features(merge_datasets(customers, products, orders))
    if sales.empty:
        raise ValueError('No valid sales records after validation')
    assert len(sales) == len(orders) and sales.order_id.is_unique
    for frame,name in zip([customers,products,orders,sales],['cleaned_customers','cleaned_products','cleaned_orders','final_sales_data']):
        frame.to_csv(processed/f'{name}.csv',index=False)
    rejected = pd.concat([f.assign(dataset=n) for f,n in [(bad_c,'customers'),(bad_p,'products'),(bad_o,'orders'),(bad_fk,'orders')]],ignore_index=True)
    rejected['source_row'] = rejected.source_row.astype('Int64')
    rejected.to_csv(processed/'rejected_records.csv',index=False)
    summary = pd.DataFrame({'dataset':names,'raw_rows':[len(x) for x in raw], 'accepted_rows':[len(customers),len(products),len(orders)]})
    summary['rejected_rows'] = summary.raw_rows-summary.accepted_rows
    summary['rejected_pct'] = (summary.rejected_rows/summary.raw_rows*100).round(2)
    assert len(rejected) == summary.rejected_rows.sum()
    summary.to_csv(reports/'data_quality_summary.csv',index=False)
    rejected.groupby(['dataset','reason']).size().rename('rows').reset_index().to_csv(reports/'rejection_reasons.csv',index=False)
    outlier_rows=[]
    for name,frame,col in [('customers',customers,'age'),('products',products,'price'),('orders',orders,'quantity')]:
        flags,low,high=detect_outliers(frame[col]); outlier_rows.append({'dataset':name,'column':col,'lower_bound':low,'upper_bound':high,'flagged_rows':int(flags.sum())})
    pd.DataFrame(outlier_rows).to_csv(reports/'outlier_summary.csv',index=False)
    kpis,monthly,category,city,product = generate_reports(sales,products,reports)
    generate_charts(monthly,category,city,product,sales,reports/'charts')
    if database_url:
        from src.database import load_database
        load_database(database_url,customers,products,orders,sales)
        logging.info('Database snapshot loaded')
    logging.info('Pipeline complete: %s',kpis)
    return summary, kpis


def main():
    import os
    parser=argparse.ArgumentParser(description='E-commerce ETL and analytics')
    parser.add_argument('--postgres',action='store_true',help='Also load into PostgreSQL using DATABASE_URL')
    args=parser.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    url=os.getenv('DATABASE_URL') if args.postgres else None
    if args.postgres and not url:
        parser.error('Set DATABASE_URL before using --postgres')
    summary,kpis=run_pipeline(database_url=url)
    print(summary.to_string(index=False)); print('\nSales KPIs:')
    for key,value in kpis.items(): print(f'{key}: {value:,.2f}' if isinstance(value,float) else f'{key}: {value:,}')

if __name__=='__main__':
    main()
