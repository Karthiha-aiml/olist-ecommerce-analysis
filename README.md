# Olist E-Commerce Analysis

End-to-end analysis of the Brazilian Olist e-commerce dataset (9 CSV files) using Python, MySQL and Power BI.

<img width="1336" height="746" alt="Screenshot 2026-12-28 220857" src="https://github.com/user-attachments/assets/9dac6991-4bf4-4276-bd15-489a23e18e3d" />

## Objective
Understand sales performance, seller distribution, delivery performance and how late delivery relates to customer review scores.

## Tools
- **Python** (pandas, matplotlib, SQLAlchemy): cleaning, analysis, data loading
- **MySQL**: database design and SQL analysis
- **Power BI**: interactive dashboard (built from the cleaned CSV files)

## Workflow
1. Inspected data quality across the 9 datasets
2. Cleaned the data, keeping the raw files unchanged
3. Performed exploratory analysis in Python
4. Loaded the cleaned data into MySQL and wrote analysis queries
5. Built a Power BI data model, DAX measures and dashboard

## Key Metrics
| Metric | Value |
|---|---|
| Total orders | 99,441 |
| Total item sales | R$ 13.59M |
| Total freight | R$ 2.25M |
| Average review score | 4.09 |
| Late delivery rate (delivered orders) | 8.11% |

## Insights
- Late deliveries are associated with much lower review scores: **2.6** (late) vs **4.3** (on time).
- Average delivery took 12.56 days, against an average estimate of 23.74 days.
- Health & beauty is the top category by sales, followed by watches & gifts.
- São Paulo has 1,849 of 3,095 sellers (about 60%).

## Recommendations
- Investigate the causes of late deliveries, starting with the sellers and regions where they occur most.
- Notify customers early when an order is likely to be late.
- Review whether delivery estimates are too conservative.

## Limitations
- The first and last months of the data are incomplete, so their order counts should not be read as real trends.
- The review comparison shows an association, not proof of cause.
- Sales values are item prices, not profit.

## Project Structure
```
data/      raw and cleaned datasets
python/    cleaning, analysis and loading scripts
sql/       table creation and analysis queries
powerbi/   olist_dashboard.pbix
reports/   summary CSV files
images/    charts and dashboard screenshot
```
