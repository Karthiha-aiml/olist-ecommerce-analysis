
from pathlib import Path
import pandas as pd

# -------------------------------------------------
# 1. PROJECT PATHS
# -------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
CLEANED_DIR = PROCESSED_DIR / "cleaned"

CLEANED_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# 2. DATASET FILES
# -------------------------------------------------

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

cleaning_reports = []

# -------------------------------------------------
# 3. PROCESS EACH DATASET
# -------------------------------------------------

for file_name in csv_files:

    print("\n" + "=" * 65)
    print(f"Cleaning: {file_name}")
    print("=" * 65)

    input_path = RAW_DIR / file_name

    df = pd.read_csv(input_path, low_memory=False)

    original_rows = len(df)
    original_missing = int(df.isnull().sum().sum())
    original_duplicates = int(df.duplicated().sum())

    # -------------------------------------------------
    # 4. REMOVE EXACT DUPLICATES
    # -------------------------------------------------

    if file_name == "olist_geolocation_dataset.csv":
        df = df.drop_duplicates().copy()

    # -------------------------------------------------
    # 5. HANDLE REVIEW TEXT MISSING VALUES
    # -------------------------------------------------

    if file_name == "olist_order_reviews_dataset.csv":

        text_columns = [
            "review_comment_title",
            "review_comment_message"
        ]

        for column in text_columns:
            df[column] = df[column].fillna("")

    # -------------------------------------------------
    # 6. HANDLE PRODUCT CATEGORY
    # -------------------------------------------------

    if file_name == "olist_products_dataset.csv":

        df["product_category_name"] = (
            df["product_category_name"].fillna("unknown")
        )

    # Other missing values are preserved.
    # For example, missing delivery dates may be valid
    # for cancelled or undelivered orders.

    # -------------------------------------------------
    # 7. SAVE CLEANED DATASET
    # -------------------------------------------------

    output_path = CLEANED_DIR / file_name

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    final_rows = len(df)
    final_missing = int(df.isnull().sum().sum())
    final_duplicates = int(df.duplicated().sum())

    cleaning_reports.append({
        "Dataset": file_name,
        "Original Rows": original_rows,
        "Final Rows": final_rows,
        "Rows Removed": original_rows - final_rows,
        "Original Missing Values": original_missing,
        "Final Missing Values": final_missing,
        "Original Duplicate Rows": original_duplicates,
        "Final Duplicate Rows": final_duplicates
    })

    print(f"Original rows       : {original_rows:,}")
    print(f"Final rows          : {final_rows:,}")
    print(f"Rows removed        : {original_rows - final_rows:,}")
    print(f"Missing values left : {final_missing:,}")
    print(f"Duplicates left     : {final_duplicates:,}")
    print("Status: Saved successfully")

# -------------------------------------------------
# 8. SAVE CLEANING REPORT
# -------------------------------------------------

report = pd.DataFrame(cleaning_reports)

report_path = PROCESSED_DIR / "data_cleaning_report.csv"

report.to_csv(report_path, index=False)

print("\n" + "=" * 65)
print("DATA CLEANING COMPLETED")
print("=" * 65)

print(f"Datasets processed: {len(cleaning_reports)}")
print(f"Cleaning report: {report_path}")
print(f"Cleaned files: {CLEANED_DIR}")
