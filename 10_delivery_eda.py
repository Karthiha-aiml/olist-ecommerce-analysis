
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
print("DELIVERY PERFORMANCE ANALYSIS")
print("=" * 60)

# Convert date columns
date_columns = [
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    df[column] = pd.to_datetime(df[column], errors="coerce")

# Consider only delivered orders with valid dates
delivered = df[
    (df["order_status"] == "delivered") &
    df["order_purchase_timestamp"].notna() &
    df["order_delivered_customer_date"].notna() &
    df["order_estimated_delivery_date"].notna()
].copy()

print("\n1. BASIC DELIVERY INFORMATION")
print("-" * 40)

print(f"Total orders in dataset : {len(df):,}")
print(f"Delivered orders        : {(df['order_status'] == 'delivered').sum():,}")
print(f"Orders used in analysis : {len(delivered):,}")

# Calculate actual and estimated delivery days
delivered["actual_delivery_days"] = (
    delivered["order_delivered_customer_date"] -
    delivered["order_purchase_timestamp"]
).dt.total_seconds() / 86400

delivered["estimated_delivery_days"] = (
    delivered["order_estimated_delivery_date"] -
    delivered["order_purchase_timestamp"]
).dt.total_seconds() / 86400

# Positive delay means late delivery
delivered["delay_days"] = (
    delivered["order_delivered_customer_date"] -
    delivered["order_estimated_delivery_date"]
).dt.total_seconds() / 86400

# On-time and late classification
delivered["delivery_status"] = delivered["delay_days"].apply(
    lambda days: "On Time" if days <= 0 else "Late"
)

# 2. Delivery time statistics
print("\n2. DELIVERY TIME STATISTICS")
print("-" * 40)

print(
    f"Average actual delivery time : "
    f"{delivered['actual_delivery_days'].mean():.2f} days"
)

print(
    f"Average estimated delivery   : "
    f"{delivered['estimated_delivery_days'].mean():.2f} days"
)

print(
    f"Minimum delivery time        : "
    f"{delivered['actual_delivery_days'].min():.2f} days"
)

print(
    f"Maximum delivery time        : "
    f"{delivered['actual_delivery_days'].max():.2f} days"
)

# 3. On-time and late delivery analysis
print("\n3. ON-TIME AND LATE DELIVERY ANALYSIS")
print("-" * 40)

delivery_counts = (
    delivered["delivery_status"]
    .value_counts()
    .reindex(["On Time", "Late"], fill_value=0)
)

delivery_percentage = delivery_counts / len(delivered) * 100

print(f"On-time deliveries : {delivery_counts['On Time']:,} "
      f"({delivery_percentage['On Time']:.2f}%)")

print(f"Late deliveries    : {delivery_counts['Late']:,} "
      f"({delivery_percentage['Late']:.2f}%)")

# 4. Delay analysis
print("\n4. DELIVERY DELAY ANALYSIS")
print("-" * 40)

late_orders = delivered[delivered["delay_days"] > 0]

print(f"Number of late orders       : {len(late_orders):,}")

if len(late_orders) > 0:
    print(
        f"Average delay among late orders : "
        f"{late_orders['delay_days'].mean():.2f} days"
    )
else:
    print("No late deliveries found.")

print(
    f"Average delivery difference (all delivered orders): "
    f"{delivered['delay_days'].mean():.2f} days"
)

# Save detailed delivery data
delivered.to_csv(
    REPORT_DIR / "delivery_performance_details.csv",
    index=False
)

# Save summary report
summary = pd.DataFrame({
    "metric": [
        "Orders analysed",
        "Average actual delivery days",
        "Average estimated delivery days",
        "On-time deliveries",
        "Late deliveries",
        "On-time percentage",
        "Late percentage",
        "Average delay among late orders"
    ],
    "value": [
        len(delivered),
        delivered["actual_delivery_days"].mean(),
        delivered["estimated_delivery_days"].mean(),
        delivery_counts["On Time"],
        delivery_counts["Late"],
        delivery_percentage["On Time"],
        delivery_percentage["Late"],
        late_orders["delay_days"].mean()
        if len(late_orders) > 0 else 0
    ]
})

summary.to_csv(
    REPORT_DIR / "delivery_performance_summary.csv",
    index=False
)

# 5. Delivery status chart
plt.figure(figsize=(8, 6))

plt.bar(
    delivery_counts.index,
    delivery_counts.values
)

plt.title("On-Time vs Late Delivery")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Orders")
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "delivery_performance.png",
    dpi=300
)

plt.close()

print("\n" + "=" * 60)
print("DELIVERY PERFORMANCE ANALYSIS COMPLETED")
print("=" * 60)

print(f"Reports saved in: {REPORT_DIR}")
print(f"Charts saved in : {IMAGE_DIR}")
