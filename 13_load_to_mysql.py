from getpass import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed" / "cleaned"

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=getpass("MySQL root password: "),
    host="127.0.0.1",
    port=3306,
    database="olist_ecommerce",
    query={"charset": "utf8mb4"},
)
engine = create_engine(url)

tables = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

for table, file in tables.items():
    df = pd.read_csv(DATA_DIR / file, encoding="utf-8-sig", dtype=str)

    # Keep leading zeros in zip codes
    for col in df.columns:
        if col.endswith("zip_code_prefix"):
            df[col] = df[col].str.zfill(5)

    # Empty the table so re-running does not duplicate rows
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {table}"))

    df.to_sql(table, engine, if_exists="append", index=False, chunksize=5000)

    with engine.connect() as conn:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
    print(f"{table}: CSV {len(df):,} | MySQL {count:,}")

print("DATA LOADING COMPLETED")