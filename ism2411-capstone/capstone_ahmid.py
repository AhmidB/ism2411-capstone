
"""
ISM2411 Capstone - Retail Store Sales Analysis
Author: Ahmid Badat
Date: December 6, 2026

Business Questions:
Question 1 (Categories & Revenue): Which product_category generates the most total revenue, and how does it compare to the other categories?  
Question 2 (Seasonality): How does total revenue change by month, and which period is highest compared to the average?  
Question 3 (Regions): Which region brings in the most total revenue, and how do order counts and average order sizes compare across regions?  
Question 4 (Customer Segments): How does average order revenue (revenue) compare across customer_segment groups?
#AI Discloser ChatGPT was used to help brainstorm my business questions aswell at to debug and expalin errors.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. LOAD

DATA_FILE = "data/capstone_retail.csv"
df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())
# Column names have spaces and capitals.
# 17 missing dates.
# 134 missing regions.
# 107 missing quantities.
# Prices are stored as text.
# Dates have different formats and invalid values.
# Categories have typos and extra spaces.
# Negative prices represent returns.
# 40 duplicate rows.
# Quantities of 0 and 9999 need checking.


# 2. CLEAN

# To standardise column names for easier access.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# To remove duplicates to avoid counting sales twice.
df = df.drop_duplicates()

# To convert dates and remove invalid dates.
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
df = df.dropna(subset=["order_date"])

# To remove dollar signs and commas to convert prices.
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False)
df["unit_price"] = df["unit_price"].astype(float)

# To remove invalid quantities.
df = df[df["quantity_sold"] != 9999]
df = df[df["quantity_sold"] != 0]

# To fill missing quantities with the median
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# To keep sales with missing regions.
df["region"] = df["region"].fillna("Unknown")

# To fix category spaces and capitalization.
df["product_category"] = df["product_category"].str.strip().str.title()

# To fix category spelling errors.
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

# To keep returns for separate analysis.
returns = df[df["unit_price"] < 0]
df = df[df["unit_price"] >= 0]

print("Clean shape:", df.shape)
print(df.isnull().sum())
print(df["product_category"].value_counts())
print(df.describe())


# 3. DERIVED COLUMNS

# Used to calculate revenue for each sale.
df["revenue"] = df["unit_price"] * df["quantity_sold"]

# Extract month and quarter for sales trends.
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter


# 4. DESCRIPTIVE SUMMARY

print("\nDescriptive stats (clean):")
print(df.describe())

print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))


# 5. BUSNESS QUESTION 1

# Which product category generates the most revenue?

category_revenue = df.groupby("product_category")["revenue"].sum().sort_values(ascending=False)

print("\nRevenue by category:")
print(category_revenue)

print("\nRevenue percentage by category:")
print((category_revenue / category_revenue.sum() * 100).round(2))

# Chart for revenue by category.

category_revenue.plot(kind="bar", color="steelblue")

plt.title("Total Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/category_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
# Electronics generated $830,518.13, or 40.97% of total revenue, compared to Furniture at 17.06%.


# 6. BUSINESS QUESTION 2

# How does total revenue change by month, and which period is highest compared to the average?

monthly_revenue = df.groupby("month")["revenue"].sum()

average_revenue = monthly_revenue.mean()

print("\nRevenue by month:")
print(monthly_revenue)

print("\nAverage monthly revenue:")
print(round(average_revenue, 2))

print("\nHighest revenue month:")
print(monthly_revenue.idxmax())

print("\nHighest monthly revenue:")
print(round(monthly_revenue.max(), 2))

print("\nPercentage above average:")
print(round((monthly_revenue.max() - average_revenue) / average_revenue * 100, 2))

# Chart for monthly revenue.

plt.figure()

monthly_revenue.plot(kind="line", marker="o", color="steelblue")

plt.axhline(average_revenue, color="red", linestyle="--", label="Average")

plt.title("Monthly Revenue in 2025")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")
plt.xticks(range(1, 13))
plt.legend()
plt.tight_layout()
plt.savefig("charts/monthly_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
# The end of the year is much higher than the begining of the year with December and November coming in on top. December earnings at $216, 243.15 which is 28.01% higher than the average

# 7. BUSINESS QUESTION 3

# Which region brings in the most total revenue, and how do order counts and average order sizes compare across regions?

region_revenue = df.groupby("region")["revenue"].sum().sort_values(ascending=False)

region_orders = df.groupby("region")["revenue"].count()

region_average = df.groupby("region")["revenue"].mean()

region_quantity = df.groupby("region")["quantity_sold"].mean()

print("\nRevenue by region:")
print(region_revenue.round(2))

print("\nOrder count by region:")
print(region_orders)

print("\nAverage order revenue by region:")
print(region_average.round(2))

print("\nAverage order quantity by region:")
print(region_quantity.round(2))

# Chart for revenue by region.

plt.figure()

region_revenue.plot(kind="bar", color="steelblue")

plt.title("Total Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/region_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
#The South region brings in the most revenue at $618,133.20 followed by west, north and east. Order couts also follow the same pattern however the average order size is dominated by the West at $482.75.

# 8. BUSINESS QUESTION 4

# How does average order revenue compare across customer segments?

segment_average = df.groupby("customer_segment")["revenue"].mean().sort_values(ascending=False)

print("\nAverage order revenue by customer segment:")
print(segment_average.round(2))

# Chart for average revenue by customer segment.

plt.figure()

segment_average.plot(kind="bar", color="steelblue")

plt.title("Average Order Revenue by Customer Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Average Revenue ($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/segment_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
# The average order is dominated by corprate customers at $651.27, followed by home office and cumsumers.


# 9. SAVE CLEAN DATA

df.to_csv("data/capstone_retail_clean.csv", index=False)

print("\nCleaned data saved successfully.")
print("Final shape:", df.shape)
