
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

# Load customer dataset
file_path = CLEANED_DIR / "olist_customers_dataset.csv"
df = pd.read_csv(file_path, low_memory=False)

print("\n" + "=" * 60)
print("CUSTOMER DATASET - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# 1. Basic customer information
print("\n1. BASIC CUSTOMER INFORMATION")
print("-" * 40)

print(f"Total customer records       : {len(df):,}")
print(f"Unique customer IDs          : {df['customer_id'].nunique():,}")
print(f"Unique actual customers      : {df['customer_unique_id'].nunique():,}")
print(f"Number of customer states    : {df['customer_state'].nunique()}")

# 2. Customer distribution by state
print("\n2. CUSTOMER DISTRIBUTION BY STATE")
print("-" * 40)

state_customers = (
    df.groupby("customer_state")["customer_unique_id"]
      .nunique()
      .sort_values(ascending=False)
      .reset_index(name="unique_customers")
)

state_customers["percentage"] = (
    state_customers["unique_customers"] /
    state_customers["unique_customers"].sum() * 100
)

print(state_customers.to_string(index=False))

state_customers.to_csv(
    REPORT_DIR / "customer_state_distribution.csv",
    index=False
)

# 3. Top 10 customer states
print("\n3. TOP 10 CUSTOMER STATES")
print("-" * 40)

top_10_states = state_customers.head(10)

print(top_10_states.to_string(index=False))

top_10_states.to_csv(
    REPORT_DIR / "top_10_customer_states.csv",
    index=False
)

# 4. Customer geographic distribution chart
plt.figure(figsize=(12, 6))

plt.bar(
    state_customers["customer_state"],
    state_customers["unique_customers"]
)

plt.title("Customer Distribution by State")
plt.xlabel("Brazilian State")
plt.ylabel("Number of Unique Customers")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "customer_state_distribution.png",
    dpi=300
)
plt.close()

# 5. Top 10 states chart
plt.figure(figsize=(10, 6))

plt.barh(
    top_10_states["customer_state"],
    top_10_states["unique_customers"]
)

plt.title("Top 10 States by Unique Customer Count")
plt.xlabel("Number of Unique Customers")
plt.ylabel("State")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "top_10_customer_states.png",
    dpi=300
)
plt.close()

print("\n" + "=" * 60)
print("CUSTOMER EDA COMPLETED")
print("=" * 60)
print(f"Reports saved in: {REPORT_DIR}")
print(f"Charts saved in : {IMAGE_DIR}")
