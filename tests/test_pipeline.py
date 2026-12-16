import pandas as pd
from sqlalchemy import create_engine, text
from main import run_pipeline
from src.extract import extract_data
from src.clean import clean_customers, clean_products, clean_orders, detect_outliers
from src.transform import validate_relationships, merge_datasets, create_features
from src.database import load_database


def prepared():
    raw=extract_data()
    c,_=clean_customers(raw[0]); p,_=clean_products(raw[1]); o,_=clean_orders(raw[2]); o,_=validate_relationships(c,p,o)
    return c,p,o,create_features(merge_datasets(c,p,o))


def test_keys_and_validity():
    c,p,o,s=prepared()
    assert c.customer_id.is_unique and p.product_id.is_unique and o.order_id.is_unique
    assert o.customer_id.isin(c.customer_id).all() and o.product_id.isin(p.product_id).all()
    assert (o.quantity>0).all() and (p.price>0).all() and o.order_date.notna().all()
    assert len(s)==4230 and s.order_id.is_unique
    assert (s.total_amount==(s.price*s.quantity).round(2)).all()


def test_date_formats_and_invalid_values():
    raw=pd.DataFrame({'order_id':['O1','O2','O3','O4'],'customer_id':['C1']*4,'product_id':['P1']*4,'quantity':['1','2','1','-2'],'order_date':['2026-01-02','02/01/2026','2026-02-30','2026-01-01']})
    good,bad=clean_orders(raw)
    assert len(good)==2 and good.order_date.nunique()==1
    assert set(bad.reason)=={'missing_or_invalid_date','missing_or_invalid_quantity'}


def test_iqr():
    flags,_,_=detect_outliers(pd.Series([1,1,2,2,3,100]))
    assert flags.iloc[-1] and not flags.iloc[0]


def test_end_to_end_and_rerun(tmp_path):
    a,k=run_pipeline(output_root=tmp_path)
    b,l=run_pipeline(output_root=tmp_path)
    pd.testing.assert_frame_equal(a,b); assert k==l
    assert a.raw_rows.sum()==5600 and a.rejected_rows.sum()==793
    assert k['total_revenue_inr']==19890163
    rejected=pd.read_csv(tmp_path/'data/processed_files/rejected_records.csv')
    assert len(rejected)==793 and rejected.source_row.notna().all()
    assert not rejected.duplicated(['dataset','source_row']).any()
    assert (tmp_path/'reports/charts/monthly_revenue.png').exists()


def test_database_snapshot_rerun(tmp_path):
    url=f'sqlite:///{tmp_path / "test.db"}'
    c,p,o,s=prepared()
    for _ in range(2): load_database(url,c,p,o,s)
    engine=create_engine(url)
    with engine.connect() as con:
        count,total=con.execute(text('SELECT COUNT(*), SUM(total_amount) FROM ecomm_sales')).one()
    assert count==4230 and total==19890163
    engine.dispose()
