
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
print("DELIVERY VS CUSTOMER SATISFACTION ANALYSIS")
print("=" * 60)

# ==========================================
# 1. LOAD DATASETS
# ==========================================

orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
reviews = pd.read_csv(DATA_DIR / "olist_order_reviews_dataset.csv")

date_columns = [
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    orders[column] = pd.to_datetime(
        orders[column],
        errors="coerce"
    )

print("\n1. DATASET INFORMATION")
print("-" * 40)

print("Total orders  :", len(orders))
print("Total reviews :", len(reviews))

# ==========================================
# 2. FILTER DELIVERED ORDERS
# ==========================================

delivered_orders = orders[
    (orders["order_status"] == "delivered") &
    orders["order_delivered_customer_date"].notna() &
    orders["order_estimated_delivery_date"].notna()
].copy()

# Calculate delivery delay in days
delivered_orders["delay_days"] = (
    delivered_orders["order_delivered_customer_date"] -
    delivered_orders["order_estimated_delivery_date"]
).dt.total_seconds() / 86400

# Classify delivery status
delivered_orders["delivery_status"] = delivered_orders[
    "delay_days"
].apply(
    lambda x: "Late" if x > 0 else "On-time"
)

print("\n2. DELIVERY CLASSIFICATION")
print("-" * 40)

print("Delivered orders analysed :", len(delivered_orders))
print(
    "On-time orders :",
    (delivered_orders["delivery_status"] == "On-time").sum()
)
print(
    "Late orders    :",
    (delivered_orders["delivery_status"] == "Late").sum()
)

# ==========================================
# 3. MERGE REVIEWS WITH ORDERS
# ==========================================

analysis_data = delivered_orders.merge(
    reviews[["order_id", "review_id", "review_score"]],
    on="order_id",
    how="inner"
)

analysis_data = analysis_data[
    analysis_data["review_score"].between(1, 5)
].copy()

print("\n3. MERGED DATA INFORMATION")
print("-" * 40)

print("Total matched review records :", len(analysis_data))
print("Unique orders                :", analysis_data["order_id"].nunique())

# ==========================================
# 4. CUSTOMER SATISFACTION ANALYSIS
# ==========================================

satisfaction_summary = analysis_data.groupby(
    "delivery_status"
).agg(
    total_reviews=("review_score", "count"),
    average_review_score=("review_score", "mean"),
    positive_reviews=("review_score", lambda x: (x >= 4).sum()),
    negative_reviews=("review_score", lambda x: (x <= 2).sum())
).reset_index()

satisfaction_summary["positive_percentage"] = (
    satisfaction_summary["positive_reviews"] /
    satisfaction_summary["total_reviews"] * 100
)

satisfaction_summary["negative_percentage"] = (
    satisfaction_summary["negative_reviews"] /
    satisfaction_summary["total_reviews"] * 100
)

print("\n4. CUSTOMER SATISFACTION BY DELIVERY STATUS")
print("-" * 40)

print(satisfaction_summary.round(2).to_string(index=False))

satisfaction_summary.to_csv(
    REPORT_DIR / "delivery_satisfaction_summary.csv",
    index=False
)

# ==========================================
# 5. REVIEW SCORE DISTRIBUTION
# ==========================================

score_distribution = pd.crosstab(
    analysis_data["delivery_status"],
    analysis_data["review_score"]
)

print("\n5. REVIEW SCORE DISTRIBUTION")
print("-" * 40)

print(score_distribution.to_string())

score_distribution.to_csv(
    REPORT_DIR / "delivery_review_score_distribution.csv"
)

# ==========================================
# 6. COMPARE AVERAGE REVIEW SCORES
# ==========================================

average_scores = satisfaction_summary.set_index(
    "delivery_status"
)["average_review_score"]

print("\n6. DELIVERY AND SATISFACTION COMPARISON")
print("-" * 40)

if "On-time" in average_scores.index and "Late" in average_scores.index:

    on_time_score = average_scores["On-time"]
    late_score = average_scores["Late"]

    score_difference = on_time_score - late_score

    print("On-time average score :", round(on_time_score, 2))
    print("Late average score    :", round(late_score, 2))
    print("Score difference     :", round(score_difference, 2))

else:
    print("Both delivery categories are not available.")

# ==========================================
# 7. CHART - AVERAGE REVIEW SCORE
# ==========================================

plt.figure(figsize=(8, 5))

plt.bar(
    satisfaction_summary["delivery_status"],
    satisfaction_summary["average_review_score"]
)

plt.title("Average Review Score by Delivery Status")
plt.xlabel("Delivery Status")
plt.ylabel("Average Review Score")
plt.ylim(0, 5)

plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "average_review_by_delivery_status.png",
    dpi=300
)

plt.close()

# ==========================================
# 8. CHART - REVIEW SCORE DISTRIBUTION
# ==========================================

score_distribution.plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("Review Score Distribution by Delivery Status")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Reviews")
plt.xticks(rotation=0)
plt.legend(title="Review Score")

plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "review_distribution_by_delivery_status.png",
    dpi=300
)

plt.close()

# ==========================================
# 9. SAVE DETAILED ANALYSIS
# ==========================================

analysis_data.to_csv(
    REPORT_DIR / "delivery_satisfaction_details.csv",
    index=False
)

# ==========================================
# COMPLETION
# ==========================================

print("\n" + "=" * 60)
print("DELIVERY VS CUSTOMER SATISFACTION ANALYSIS COMPLETED")
print("=" * 60)

print("Reports saved in:", REPORT_DIR)
print("Charts saved in :", IMAGE_DIR)
