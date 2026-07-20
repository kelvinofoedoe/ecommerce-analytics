import pandas as pd
from sqlalchemy import create_engine
import os

# Database connection
engine = create_engine('postgresql://postgres:Password#08@localhost:5432/olist_ecommerce')

# Path to your data
data_path = os.path.expanduser('~/projects/ecommerce-analytics/archive-2/')

# Files to load
tables = {
    'customers':        'olist_customers_dataset.csv',
    'geolocation':      'olist_geolocation_dataset.csv',
    'order_items':      'olist_order_items_dataset.csv',
    'order_payments':   'olist_order_payments_dataset.csv',
    'order_reviews':    'olist_order_reviews_dataset.csv',
    'orders':           'olist_orders_dataset.csv',
    'products':         'olist_products_dataset.csv',
    'sellers':          'olist_sellers_dataset.csv',
    'category_translation': 'product_category_name_translation.csv',
}

# Load each file into PostgreSQL
for table_name, file_name in tables.items():
    file_path = os.path.join(data_path, file_name)
    print(f'Loading {file_name}...')
    df = pd.read_csv(file_path)
    df.to_sql(table_name, engine, if_exists='replace', index=False)
    print(f'✓ {table_name} loaded — {len(df)} rows')

print('\nAll tables loaded successfully!')