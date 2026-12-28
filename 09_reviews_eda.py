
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

# Load review dataset
file_path = CLEANED_DIR / "olist_order_reviews_dataset.csv"

df = pd.read_csv(file_path, low_memory=False)

print("\n" + "=" * 60)
print("CUSTOMER REVIEW - SATISFACTION ANALYSIS")
print("=" * 60)

# 1. Basic review information
print("\n1. BASIC REVIEW INFORMATION")
print("-" * 40)

print(f"Total review records : {len(df):,}")
print(f"Unique review IDs    : {df['review_id'].nunique():,}")
print(f"Unique orders        : {df['order_id'].nunique():,}")

# 2. Review score analysis
print("\n2. REVIEW SCORE ANALYSIS")
print("-" * 40)

print("Average review score:", round(df["review_score"].mean(), 2))
print("Highest review score:", df["review_score"].max())
print("Lowest review score :", df["review_score"].min())

score_distribution = (
    df["review_score"]
    .value_counts()
    .sort_index()
    .reset_index()
)

score_distribution.columns = ["review_score", "review_count"]

score_distribution["percentage"] = (
    score_distribution["review_count"] /
    score_distribution["review_count"].sum() * 100
)

print("\nReview score distribution:")
print(score_distribution.to_string(index=False))

score_distribution.to_csv(
    REPORT_DIR / "review_score_distribution.csv",
    index=False
)

# 3. Positive, neutral and negative reviews
print("\n3. CUSTOMER SATISFACTION DISTRIBUTION")
print("-" * 40)

df["satisfaction_category"] = df["review_score"].map(
    lambda score:
        "Positive" if score >= 4
        else "Neutral" if score == 3
        else "Negative"
)

satisfaction = (
    df["satisfaction_category"]
    .value_counts()
    .reindex(["Positive", "Neutral", "Negative"], fill_value=0)
    .reset_index()
)

satisfaction.columns = ["category", "review_count"]

satisfaction["percentage"] = (
    satisfaction["review_count"] /
    satisfaction["review_count"].sum() * 100
)

print(satisfaction.to_string(index=False))

satisfaction.to_csv(
    REPORT_DIR / "customer_satisfaction_analysis.csv",
    index=False
)

# 4. Review comment analysis
print("\n4. REVIEW COMMENT ANALYSIS")
print("-" * 40)

# Empty strings are treated as missing for this analysis.
title = df["review_comment_title"].fillna("").astype(str).str.strip()
message = df["review_comment_message"].fillna("").astype(str).str.strip()

title_available = title.ne("").sum()
message_available = message.ne("").sum()

print(f"Reviews with comment title   : {title_available:,}")
print(f"Reviews with comment message : {message_available:,}")
print(f"Reviews without message      : {message.eq('').sum():,}")

# 5. Save review score chart
plt.figure(figsize=(9, 6))

plt.bar(
    score_distribution["review_score"].astype(str),
    score_distribution["review_count"]
)

plt.title("Customer Review Score Distribution")
plt.xlabel("Review Score")
plt.ylabel("Number of Reviews")
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "review_score_distribution.png",
    dpi=300
)
plt.close()

# 6. Save satisfaction chart
plt.figure(figsize=(9, 6))

plt.bar(
    satisfaction["category"],
    satisfaction["review_count"]
)

plt.title("Customer Satisfaction Distribution")
plt.xlabel("Satisfaction Category")
plt.ylabel("Number of Reviews")
plt.tight_layout()

plt.savefig(
    IMAGE_DIR / "customer_satisfaction_distribution.png",
    dpi=300
)
plt.close()

print("\n" + "=" * 60)
print("CUSTOMER REVIEW ANALYSIS COMPLETED")
print("=" * 60)

print(f"Reports saved in: {REPORT_DIR}")
print(f"Charts saved in : {IMAGE_DIR}")
