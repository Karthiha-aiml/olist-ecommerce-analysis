
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEANED_DIR = PROJECT_DIR / "data" / "processed" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"
IMAGE_DIR = PROJECT_DIR / "images"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# Load payment dataset
file_path = CLEANED_DIR / "olist_order_payments_dataset.csv"
df = pd.read_csv(file_path, low_memory=False)

print("\n" + "=" * 60)
print("ORDER PAYMENT - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# 1. Basic payment information
print("\n1. BASIC PAYMENT INFORMATION")
print("-" * 40)

print(f"Total payment records : {len(df):,}")
print(f"Unique orders         : {df['order_id'].nunique():,}")
print(f"Payment methods       : {df['payment_type'].nunique()}")

# 2. Payment value analysis
print("\n2. PAYMENT VALUE ANALYSIS")
print("-" * 40)

print(f"Total payment value : R$ {df['payment_value'].sum():,.2f}")
print(f"Average payment     : R$ {df['payment_value'].mean():,.2f}")
print(f"Highest payment     : R$ {df['payment_value'].max():,.2f}")
print(f"Lowest payment      : R$ {df['payment_value'].min():,.2f}")

# 3. Payment method distribution
print("\n3. PAYMENT METHOD DISTRIBUTION")
print("-" * 40)

payment_methods = (
    df.groupby("payment_type")
    .agg(
        payment_records=("payment_type", "count"),
        total_payment_value=("payment_value", "sum"),
        average_payment_value=("payment_value", "mean")
    )
    .reset_index()
    .sort_values("payment_records", ascending=False)
)

payment_methods["percentage"] = (
    payment_methods["payment_records"] /
    len(df) * 100
)

print(payment_methods.to_string(index=False))

payment_methods.to_csv(
    REPORT_DIR / "payment_method_analysis.csv",
    index=False
)

# 4. Installment analysis
print("\n4. INSTALLMENT ANALYSIS")
print("-" * 40)

print(f"Average installments : {df['payment_installments'].mean():.2f}")
print(f"Maximum installments : {df['payment_installments'].max()}")
print(f"Minimum installments : {df['payment_installments'].min()}")

installments = (
    df.groupby("payment_installments")
    .size()
    .reset_index(name="payment_records")
    .sort_values("payment_installments")
)

print("\nInstallment distribution:")
print(installments.to_string(index=False))

installments.to_csv(
    REPORT_DIR / "installment_analysis.csv",
    index=False
)

# 5. Payment method chart
plt.figure(figsize=(10, 6))

plt.bar(
    payment_methods["payment_type"],
    payment_methods["payment_records"]
)

plt.title("Payment Method Distribution")
plt.xlabel("Payment Method")
plt.ylabel("Number of Payment Records")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "payment_method_distribution.png",
    dpi=300
)
plt.close()

# 6. Payment value by method chart
plt.figure(figsize=(10, 6))

plt.bar(
    payment_methods["payment_type"],
    payment_methods["total_payment_value"]
)

plt.title("Total Payment Value by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Total Payment Value (R$)")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "payment_value_by_method.png",
    dpi=300
)
plt.close()

print("\n" + "=" * 60)
print("PAYMENT ANALYSIS COMPLETED")
print("=" * 60)
print(f"Reports saved in: {REPORT_DIR}")
print(f"Charts saved in : {IMAGE_DIR}")
