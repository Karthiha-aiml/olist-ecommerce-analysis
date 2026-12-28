
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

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

column_reports = []
file_reports = []

for file_name in csv_files:

    print(f"\nAnalysing: {file_name}")

    file_path = RAW_DIR / file_name
    df = pd.read_csv(file_path, low_memory=False)

    rows, columns = df.shape

    # Exact duplicate check across the complete file
    duplicate_rows = df.duplicated().sum()

    file_reports.append({
        "File": file_name,
        "Rows": rows,
        "Columns": columns,
        "Exact Duplicate Rows": duplicate_rows
    })

    # Column-level missing values and data types
    for column in df.columns:

        missing = df[column].isnull().sum()

        column_reports.append({
            "File": file_name,
            "Column": column,
            "Data Type": str(df[column].dtype),
            "Missing Values": missing,
            "Missing Percentage": round(
                (missing / rows) * 100, 2
            )
        })

    print(f"Rows: {rows:,}")
    print(f"Exact duplicate rows: {duplicate_rows:,}")

    missing_columns = df.columns[df.isnull().any()].tolist()

    if missing_columns:
        print("Columns containing missing values:")
        for column in missing_columns:
            print(
                f"  {column}: {df[column].isnull().sum():,}"
            )
    else:
        print("No missing values.")

# Create reports
file_report = pd.DataFrame(file_reports)
column_report = pd.DataFrame(column_reports)

file_report.to_csv(
    PROCESSED_DIR / "file_quality_summary.csv",
    index=False
)

column_report.to_csv(
    PROCESSED_DIR / "column_quality_report.csv",
    index=False
)

print("\n" + "=" * 60)
print("DETAILED DATA QUALITY ANALYSIS COMPLETED")
print("=" * 60)
print("Reports saved in data/processed/")
