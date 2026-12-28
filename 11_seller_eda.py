
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed" / "cleaned"
REPORT_DIR = BASE_DIR / "reports"
IMAGE_DIR = BASE_DIR / "images"

REPORT_DIR.mkdir(exist_ok=True)
IMAGE_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("SELLER PERFORMANCE ANALYSIS")
print("=" * 60)

# Load datasets
order_items = pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv")
sellers = pd.read_csv(DATA_DIR / "olist_sellers_dataset.csv")

print("\n1. BASIC SELLER INFORMATION")
print("-" * 40)

print("Total sellers in dataset :", sellers["seller_id"].nunique())
print("Sellers with sales       :", order_items["seller_id"].nunique())
print("Total order items        :", len(order_items))
print("Unique orders            :", order_items["order_id"].nunique())

# Merge order items with seller details
seller_data = order_items.merge(
    sellers,
    on="seller_id",
    how="left"
)

# Seller-wise performance
seller_performance = seller_data.groupby(
    ["seller_id", "seller_state"]
).agg(
    total_orders=("order_id", "nunique"),
    total_items_sold=("order_item_id", "count"),
    total_sales=("price", "sum"),
    total_freight=("freight_value", "sum"),
    average_item_price=("price", "mean"),
    average_freight=("freight_value", "mean")
).reset_index()

seller_performance = seller_performance.sort_values(
    by="total_sales",
    ascending=False
)

seller_performance.to_csv(
    REPORT_DIR / "seller_performance_analysis.csv",
    index=False
)

print("\n2. SELLER PERFORMANCE SUMMARY")
print("-" * 40)

print("Active sellers analysed :", len(seller_performance))
print(
    "Total sales value       : R$",
    round(seller_performance["total_sales"].sum(), 2)
)
print(
    "Total freight value     : R$",
    round(seller_performance["total_freight"].sum(), 2)
)
print(
    "Average sales per seller: R$",
    round(seller_performance["total_sales"].mean(), 2)
)

# Top 10 sellers by sales
top_10_sellers = seller_performance.head(10)

print("\n3. TOP 10 SELLERS BY SALES")
print("-" * 40)

print(
    top_10_sellers[
        [
            "seller_id",
            "seller_state",
            "total_orders",
            "total_items_sold",
            "total_sales"
        ]
    ].to_string(index=False)
)

top_10_sellers.to_csv(
    REPORT_DIR / "top_10_sellers_by_sales.csv",
    index=False
)

# Seller state distribution
state_distribution = (
    sellers["seller_state"]
    .value_counts()
    .reset_index()
)

state_distribution.columns = ["seller_state", "seller_count"]

state_distribution.to_csv(
    REPORT_DIR / "seller_state_distribution.csv",
    index=False
)

print("\n4. SELLER STATE DISTRIBUTION")
print("-" * 40)

print(state_distribution.to_string(index=False))

# Chart 1: Top 10 sellers by sales
plt.figure(figsize=(12, 6))

plt.bar(
    top_10_sellers["seller_id"].str[:8],
    top_10_sellers["total_sales"]
)

plt.title("Top 10 Sellers by Total Sales")
plt.xlabel("Seller ID (First 8 Characters)")
plt.ylabel("Total Sales (R$)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "top_10_sellers_by_sales.png",
    dpi=300
)
plt.close()

# Chart 2: Seller distribution by state
plt.figure(figsize=(10, 6))

plt.bar(
    state_distribution["seller_state"],
    state_distribution["seller_count"]
)

plt.title("Seller Distribution by State")
plt.xlabel("Seller State")
plt.ylabel("Number of Sellers")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "seller_state_distribution.png",
    dpi=300
)
plt.close()

print("\n" + "=" * 60)
print("SELLER PERFORMANCE ANALYSIS COMPLETED")
print("=" * 60)

print("Reports saved in:", REPORT_DIR)
print("Charts saved in :", IMAGE_DIR)
