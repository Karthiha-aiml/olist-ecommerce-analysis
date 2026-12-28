
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEANED_DIR = PROJECT_DIR / "data" / "processed" / "cleaned"
REPORT_DIR = PROJECT_DIR / "data" / "processed"

expected_rows = {
    "olist_customers_dataset.csv": 99441,
    "olist_geolocation_dataset.csv": 738332,
    "olist_order_items_dataset.csv": 112650,
    "olist_order_payments_dataset.csv": 103886,
    "olist_order_reviews_dataset.csv": 99224,
    "olist_orders_dataset.csv": 99441,
    "olist_products_dataset.csv": 32951,
    "olist_sellers_dataset.csv": 3095,
    "product_category_name_translation.csv": 71
}

validation_results = []

print("\n" + "=" * 65)
print("CLEANED DATASET VALIDATION")
print("=" * 65)

for file_name, expected_count in expected_rows.items():

    file_path = CLEANED_DIR / file_name

    print(f"\nValidating: {file_name}")

    if not file_path.exists():
        print("ERROR: File not found!")
        continue

    df = pd.read_csv(file_path, low_memory=False)

    actual_rows = len(df)
    columns = len(df.columns)
    missing_values = int(df.isnull().sum().sum())
    duplicates = int(df.duplicated().sum())

    row_check = actual_rows == expected_count
    duplicate_check = duplicates == 0

    status = "PASS" if row_check and duplicate_check else "CHECK"

    print(f"Rows             : {actual_rows:,}")
    print(f"Columns          : {columns}")
    print(f"Missing values   : {missing_values:,}")
    print(f"Duplicate rows   : {duplicates:,}")
    print(f"Status           : {status}")

    validation_results.append({
        "dataset": file_name,
        "rows": actual_rows,
        "columns": columns,
        "missing_values": missing_values,
        "duplicate_rows": duplicates,
        "expected_rows": expected_count,
        "row_count_check": row_check,
        "duplicate_check": duplicate_check,
        "status": status
    })

report = pd.DataFrame(validation_results)

report_path = REPORT_DIR / "cleaning_validation_report.csv"
report.to_csv(report_path, index=False)

print("\n" + "=" * 65)
print("VALIDATION COMPLETED")
print("=" * 65)
print(f"Datasets validated: {len(report)}")
print(f"Passed: {(report['status'] == 'PASS').sum()}")
print(f"Need checking: {(report['status'] == 'CHECK').sum()}")
print(f"Report saved: {report_path}")
