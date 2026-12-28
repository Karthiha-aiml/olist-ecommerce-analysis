
from pathlib import Path
import pandas as pd

# Project directory paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Dataset files
csv_files = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv"
]

results = []

print("\nOLIST E-COMMERCE DATASET INSPECTION")
print("=" * 60)

for file_name in csv_files:

    file_path = RAW_DIR / file_name

    if not file_path.exists():
        print(f"\nMissing file: {file_name}")
        continue

    print(f"\nInspecting: {file_name}")

    total_rows = 0
    total_missing = 0
    total_duplicates = 0
    columns = []

    # Process data in chunks to reduce memory usage
    for chunk in pd.read_csv(file_path, chunksize=100000):

        if not columns:
            columns = list(chunk.columns)

        total_rows += len(chunk)
        total_missing += chunk.isnull().sum().sum()
        total_duplicates += chunk.duplicated().sum()

    print(f"Rows           : {total_rows:,}")
    print(f"Columns        : {len(columns)}")
    print(f"Missing Values : {total_missing:,}")
    print(f"Duplicate Rows : {total_duplicates:,}")

    results.append({
        "File Name": file_name,
        "Rows": total_rows,
        "Columns": len(columns),
        "Missing Values": total_missing,
        "Duplicate Rows": total_duplicates
    })

# Save inspection report
summary = pd.DataFrame(results)

output_file = PROCESSED_DIR / "initial_dataset_inspection.csv"
summary.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("DATASET INSPECTION COMPLETED")
print(f"Files inspected: {len(results)}")
print(f"Report saved: {output_file}")
