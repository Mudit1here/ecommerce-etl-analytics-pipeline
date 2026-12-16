from sqlalchemy import (create_engine, MetaData, Table, Column, String, Integer, Numeric, Date, ForeignKey, CheckConstraint)
import pandas as pd


def load_database(url, customers, products, orders, sales):
    """Replace this project's snapshot transactionally (not an incremental pipeline)."""
    engine=create_engine(url)
    metadata=MetaData()
    c=Table('ecomm_customers',metadata,Column('customer_id',String,primary_key=True),Column('name',String,nullable=False),Column('city',String,nullable=False),Column('age',Integer))
    p=Table('ecomm_products',metadata,Column('product_id',String,primary_key=True),Column('product_name',String,nullable=False),Column('category',String,nullable=False),Column('price',Numeric(14,2),nullable=False),CheckConstraint('price > 0'))
    o=Table('ecomm_orders',metadata,Column('order_id',String,primary_key=True),Column('customer_id',String,ForeignKey('ecomm_customers.customer_id'),nullable=False),Column('product_id',String,ForeignKey('ecomm_products.product_id'),nullable=False),Column('quantity',Integer,nullable=False),Column('order_date',Date,nullable=False),CheckConstraint('quantity > 0'))
    s=Table('ecomm_sales',metadata,Column('order_id',String,ForeignKey('ecomm_orders.order_id'),primary_key=True),Column('total_amount',Numeric(18,2),nullable=False),Column('order_month',String,nullable=False),Column('age_group',String,nullable=False))
    try:
        with engine.begin() as con:
            if engine.dialect.name=='sqlite':
                con.exec_driver_sql('PRAGMA foreign_keys=ON')
            metadata.create_all(con)
            for table in [s,o,p,c]: con.execute(table.delete())
            for table,frame in [(c,customers),(p,products),(o,orders),(s,sales)]:
                clean=frame[list(table.columns.keys())].copy()
                if 'order_date' in clean: clean['order_date']=clean.order_date.dt.date
                rows=clean.astype(object).where(pd.notna(clean),None).to_dict('records')
                if rows: con.execute(table.insert(),rows)
    finally:
        engine.dispose()
