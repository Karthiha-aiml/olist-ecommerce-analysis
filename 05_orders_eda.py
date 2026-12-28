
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

# Load orders dataset
file_path = CLEANED_DIR / "olist_orders_dataset.csv"
df = pd.read_csv(file_path, low_memory=False)

print("\n" + "=" * 60)
print("ORDERS DATASET - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# 1. Basic information
print("\n1. BASIC INFORMATION")
print("-" * 40)
print(f"Total orders: {len(df):,}")
print(f"Total columns: {len(df.columns)}")
print(f"Unique customers: {df['customer_id'].nunique():,}")

# 2. Order status distribution
print("\n2. ORDER STATUS DISTRIBUTION")
print("-" * 40)

status_counts = df["order_status"].value_counts()
print(status_counts)

status_counts.to_csv(REPORT_DIR / "order_status_distribution.csv")

# 3. Convert purchase timestamp to datetime
df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"], errors="coerce"
)

# 4. Date coverage
print("\n3. ORDER DATE COVERAGE")
print("-" * 40)

print("First order date:", df["order_purchase_timestamp"].min())
print("Last order date :", df["order_purchase_timestamp"].max())

# 5. Monthly order trends
print("\n4. MONTHLY ORDER TRENDS")
print("-" * 40)

df["order_month"] = (
    df["order_purchase_timestamp"].dt.to_period("M").astype(str)
)

monthly_orders = (
    df.dropna(subset=["order_purchase_timestamp"])
      .groupby("order_month")
      .size()
      .reset_index(name="total_orders")
)

print(monthly_orders.to_string(index=False))

monthly_orders.to_csv(
    REPORT_DIR / "monthly_order_trends.csv", index=False
)

# 6. Delivered, cancelled and unavailable orders
print("\n5. IMPORTANT ORDER STATUS COUNTS")
print("-" * 40)

for status in ["delivered", "canceled", "unavailable"]:
    count = int((df["order_status"] == status).sum())
    percentage = count / len(df) * 100
    print(f"{status.title():15}: {count:,} ({percentage:.2f}%)")

# 7. Plot order status distribution
plt.figure(figsize=(10, 6))
status_counts.plot(kind="bar")
plt.title("Order Status Distribution")
plt.xlabel("Order Status")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(IMAGE_DIR / "order_status_distribution.png", dpi=300)
plt.close()

# 8. Plot monthly order trends
plt.figure(figsize=(12, 6))
plt.plot(
    monthly_orders["order_month"],
    monthly_orders["total_orders"],
    marker="o"
)
plt.title("Monthly Order Trends")
plt.xlabel("Month")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.savefig(IMAGE_DIR / "monthly_order_trends.png", dpi=300)
plt.close()

print("\n" + "=" * 60)
print("ORDERS EDA COMPLETED")
print("=" * 60)
print(f"Reports saved in: {REPORT_DIR}")
print(f"Charts saved in : {IMAGE_DIR}")
