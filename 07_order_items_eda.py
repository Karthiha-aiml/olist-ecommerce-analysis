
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

# Load datasets
items_path = CLEANED_DIR / "olist_order_items_dataset.csv"
products_path = CLEANED_DIR / "olist_products_dataset.csv"
translation_path = CLEANED_DIR / "product_category_name_translation.csv"

items = pd.read_csv(items_path, low_memory=False)
products = pd.read_csv(products_path, low_memory=False)
translations = pd.read_csv(translation_path, low_memory=False)

print("\n" + "=" * 60)
print("ORDER ITEMS - SALES ANALYSIS")
print("=" * 60)

# 1. Basic information
print("\n1. BASIC SALES INFORMATION")
print("-" * 40)

print(f"Total order items : {len(items):,}")
print(f"Unique orders     : {items['order_id'].nunique():,}")
print(f"Unique products   : {items['product_id'].nunique():,}")
print(f"Unique sellers    : {items['seller_id'].nunique():,}")

# 2. Price and freight analysis
print("\n2. PRICE AND FREIGHT ANALYSIS")
print("-" * 40)

print(f"Total item sales value : R$ {items['price'].sum():,.2f}")
print(f"Total freight value    : R$ {items['freight_value'].sum():,.2f}")
print(f"Average item price     : R$ {items['price'].mean():,.2f}")
print(f"Highest item price     : R$ {items['price'].max():,.2f}")
print(f"Lowest item price      : R$ {items['price'].min():,.2f}")
print(f"Average freight value  : R$ {items['freight_value'].mean():,.2f}")

# 3. Product-level sales analysis
print("\n3. PRODUCT-LEVEL SALES ANALYSIS")
print("-" * 40)

product_sales = (
    items.groupby("product_id")
    .agg(
        total_quantity=("order_item_id", "count"),
        total_sales=("price", "sum"),
        average_price=("price", "mean")
    )
    .reset_index()
)

product_sales = product_sales.merge(
    products[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

product_sales = product_sales.merge(
    translations,
    on="product_category_name",
    how="left"
)

product_sales["product_category_name_english"] = (
    product_sales["product_category_name_english"]
    .fillna("unknown")
)

top_products = product_sales.sort_values(
    "total_sales", ascending=False
).head(10)

print("\nTop 10 products by sales value:")
print(
    top_products[
        ["product_id", "product_category_name_english",
         "total_quantity", "total_sales"]
    ].to_string(index=False)
)

top_products.to_csv(
    REPORT_DIR / "top_10_products_by_sales.csv",
    index=False
)

# 4. Category-level sales analysis
print("\n4. CATEGORY-LEVEL SALES ANALYSIS")
print("-" * 40)

category_sales = (
    product_sales.groupby("product_category_name_english")
    .agg(
        total_quantity=("total_quantity", "sum"),
        total_sales=("total_sales", "sum")
    )
    .reset_index()
    .sort_values("total_sales", ascending=False)
)

print("\nTop 10 categories by sales value:")
print(category_sales.head(10).to_string(index=False))

category_sales.to_csv(
    REPORT_DIR / "category_sales_analysis.csv",
    index=False
)

# 5. Category sales chart
top_categories = category_sales.head(10)

plt.figure(figsize=(12, 6))
plt.barh(
    top_categories["product_category_name_english"],
    top_categories["total_sales"]
)
plt.title("Top 10 Product Categories by Sales Value")
plt.xlabel("Sales Value (R$)")
plt.ylabel("Product Category")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "top_10_categories_by_sales.png",
    dpi=300
)
plt.close()

print("\n" + "=" * 60)
print("ORDER ITEMS ANALYSIS COMPLETED")
print("=" * 60)
print(f"Reports saved in: {REPORT_DIR}")
print(f"Charts saved in : {IMAGE_DIR}")
