
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed" / "cleaned"
REPORT_DIR = BASE_DIR / "reports"
IMAGE_DIR = BASE_DIR / "images"

REPORT_DIR.mkdir(exist_ok=True)
IMAGE_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("CUSTOMER RFM ANALYSIS")
print("=" * 60)

# ==========================================
# 1. LOAD DATASETS
# ==========================================

orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
customers = pd.read_csv(DATA_DIR / "olist_customers_dataset.csv")
payments = pd.read_csv(DATA_DIR / "olist_order_payments_dataset.csv")

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"],
    errors="coerce"
)

print("\n1. DATASET INFORMATION")
print("-" * 40)

print("Total orders    :", len(orders))
print("Total customers :", len(customers))
print("Payment records :", len(payments))

# ==========================================
# 2. PREPARE CUSTOMER PURCHASE DATA
# ==========================================

# Use successfully delivered orders only
delivered_orders = orders[
    (orders["order_status"] == "delivered") &
    orders["order_purchase_timestamp"].notna()
].copy()

# Calculate total payment per order
order_payments = payments.groupby(
    "order_id"
)["payment_value"].sum().reset_index()

order_payments.rename(
    columns={"payment_value": "order_payment"},
    inplace=True
)

# Add customer unique ID
purchase_data = delivered_orders.merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)

# Add payment information
purchase_data = purchase_data.merge(
    order_payments,
    on="order_id",
    how="left"
)

purchase_data["order_payment"] = (
    purchase_data["order_payment"].fillna(0)
)

purchase_data = purchase_data.dropna(
    subset=["customer_unique_id"]
)

print("\n2. PURCHASE DATA PREPARATION")
print("-" * 40)

print("Delivered orders       :", len(purchase_data))
print("Unique customers       :", purchase_data["customer_unique_id"].nunique())
print("Orders with payment    :", purchase_data["order_payment"].notna().sum())

# ==========================================
# 3. CALCULATE RFM METRICS
# ==========================================

snapshot_date = (
    purchase_data["order_purchase_timestamp"].max()
    + pd.Timedelta(days=1)
)

rfm = purchase_data.groupby(
    "customer_unique_id"
).agg(
    recency=("order_purchase_timestamp", "max"),
    frequency=("order_id", "nunique"),
    monetary=("order_payment", "sum")
).reset_index()

rfm["recency"] = (
    snapshot_date - rfm["recency"]
).dt.days

print("\n3. RFM METRICS")
print("-" * 40)

print("Analysis reference date :", snapshot_date.date())
print("Customers analysed      :", len(rfm))
print("Average recency          :", round(rfm["recency"].mean(), 2), "days")
print("Average frequency        :", round(rfm["frequency"].mean(), 2))
print("Average monetary value   : R$", round(rfm["monetary"].mean(), 2))

# ==========================================
# 4. ASSIGN RFM SCORES
# ==========================================

# Rank first to handle repeated values safely
rfm["R_score"] = pd.qcut(
    rfm["recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

rfm["F_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["M_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["RFM_score"] = (
    rfm["R_score"].astype(str) +
    rfm["F_score"].astype(str) +
    rfm["M_score"].astype(str)
)

rfm["RFM_total"] = (
    rfm["R_score"] +
    rfm["F_score"] +
    rfm["M_score"]
)

# ==========================================
# 5. CUSTOMER SEGMENTATION
# ==========================================

def assign_segment(row):

    r = row["R_score"]
    f = row["F_score"]
    m = row["M_score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif f >= 4 and r >= 3:
        return "Loyal Customers"

    elif r >= 4 and f >= 2:
        return "Potential Loyalists"

    elif r >= 4 and f == 1:
        return "New Customers"

    elif r <= 2 and f >= 3:
        return "At Risk"

    elif r <= 2 and f <= 2:
        return "Hibernating"

    else:
        return "Need Attention"


rfm["customer_segment"] = rfm.apply(
    assign_segment,
    axis=1
)

print("\n4. CUSTOMER SEGMENTATION")
print("-" * 40)

segment_summary = rfm.groupby(
    "customer_segment"
).agg(
    customer_count=("customer_unique_id", "count"),
    average_recency=("recency", "mean"),
    average_frequency=("frequency", "mean"),
    average_monetary=("monetary", "mean"),
    total_revenue=("monetary", "sum")
).reset_index()

segment_summary["customer_percentage"] = (
    segment_summary["customer_count"] /
    len(rfm) * 100
)

print(segment_summary.round(2).to_string(index=False))

# ==========================================
# 6. SAVE REPORTS
# ==========================================

rfm.to_csv(
    REPORT_DIR / "customer_rfm_analysis.csv",
    index=False
)

segment_summary.to_csv(
    REPORT_DIR / "customer_rfm_segment_summary.csv",
    index=False
)

# ==========================================
# 7. TOP CUSTOMERS
# ==========================================

top_customers = rfm.sort_values(
    by="monetary",
    ascending=False
).head(10)

top_customers.to_csv(
    REPORT_DIR / "top_10_customers_by_monetary.csv",
    index=False
)

print("\n5. TOP 10 CUSTOMERS BY MONETARY VALUE")
print("-" * 40)

print(
    top_customers[
        [
            "customer_unique_id",
            "recency",
            "frequency",
            "monetary",
            "customer_segment"
        ]
    ].round(2).to_string(index=False)
)

# ==========================================
# 8. CHART - CUSTOMER SEGMENTS
# ==========================================

plt.figure(figsize=(11, 6))

plt.bar(
    segment_summary["customer_segment"],
    segment_summary["customer_count"]
)

plt.title("Customer Distribution by RFM Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Number of Customers")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "customer_rfm_segments.png",
    dpi=300
)

plt.close()

# ==========================================
# 9. CHART - REVENUE BY SEGMENT
# ==========================================

plt.figure(figsize=(11, 6))

plt.bar(
    segment_summary["customer_segment"],
    segment_summary["total_revenue"]
)

plt.title("Total Revenue by Customer Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Total Payment Value (R$)")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "rfm_revenue_by_segment.png",
    dpi=300
)

plt.close()

# ==========================================
# COMPLETION
# ==========================================

print("\n" + "=" * 60)
print("CUSTOMER RFM ANALYSIS COMPLETED")
print("=" * 60)

print("Reports saved in:", REPORT_DIR)
print("Charts saved in :", IMAGE_DIR)
