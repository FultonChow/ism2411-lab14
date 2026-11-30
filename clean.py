"""
SELF-ASSESSMENT REFLECTION
1. "Fill" is the most ambiguous because replacing blanks with an average creates fake numbers. On real data, I would first ask why the values are missing and whether outliers are skewing the mean.
2. Yes—I reviewed my comments to make sure they explain the business reason behind each step (like removing placeholder 9,999 entries) rather than just describing the code.
3. The biggest surprise in .describe() was seeing negative numbers for returns and extreme 9,999 placeholders that heavily skewed the averages.
"""

import pandas as pd

# ==========================================
# EXERCISE 1: Inspect
# ==========================================
df = pd.read_csv("data/messy_sales.csv")
print("--- Exercise 1: Info & Missing Values ---")
print(df.info())
print("\nMissing values per column:\n", df.isnull().sum())
print("\nMissing percentage per column:\n", (df.isnull().mean() * 100).round(2))

# Data Quality Observations (Update exact %/counts from your terminal output above):
# 1. 'Unit Price' is stored as dtype object instead of float because values include '$' and ',' characters.
# 2. 'Order Date' is stored as dtype object instead of datetime64 and contains inconsistent date formats or invalid strings.
# 3. Columns such as 'Order ID', 'Order Date', and 'Quantity Sold' have non-null counts below 4,800 (missing values present).


# ==========================================
# EXERCISE 2: Standardize column names
# ==========================================
df.columns = df.columns.str.lower().str.replace(" ", "_")
print("\n--- Exercise 2: Standardized Columns ---")
print(df.columns.tolist())


# ==========================================
# EXERCISE 3: Handle missing values
# ==========================================
print("\n--- Exercise 3: Missing Values ---")
print("Shape before dropping:", df.shape)

# Drop rows missing essential identifiers (order_id, order_date) because transactions cannot be tracked or analyzed over time without them
df = df.dropna(subset=["order_id", "order_date"])

# Clean currency symbols from unit_price first in case unit_price has missing values that need filling with the mean
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# Fill missing values in numeric columns (quantity_sold and unit_price) with the column mean to preserve valid transaction records
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].mean())
df["unit_price"] = df["unit_price"].fillna(df["unit_price"].mean())

print("Shape after dropping:", df.shape)
print("Remaining nulls in targeted columns:\n", df[["order_id", "order_date", "unit_price", "quantity_sold"]].isnull().sum())


# ==========================================
# EXERCISE 4: Fix types
# ==========================================
print("\n--- Exercise 4: Fix Types ---")
# Convert order_date to datetime; inconsistent formats or text like 'TBD' become NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
print("Invalid dates converted to NaT:", df["order_date"].isnull().sum())

# Ensure unit_price is float and quantity_sold is integer for accurate math
df["unit_price"] = df["unit_price"].astype(float)
df["quantity_sold"] = df["quantity_sold"].astype(int)

# Calculate total revenue per row (keeps negative values for customer returns)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print("\nUpdated dtypes:\n", df.dtypes)


# ==========================================
# EXERCISE 5: Check duplicates
# ==========================================
print("\n--- Exercise 5: Duplicates ---")
print("Duplicate rows found:", df.duplicated().sum())

# Remove exact duplicate rows so sales and revenue are not double-counted
df = df.drop_duplicates()
print("Shape after dropping duplicates:", df.shape)


# ==========================================
# EXERCISE 6: Describe
# ==========================================
print("\n--- Exercise 6: Summary Statistics ---")
print(df.describe())

# Suspicious Statistics & Business Explanations:
# 1. Max quantity_sold is 9,999, which pulls the mean well above the 50% median. Business explanation: 9,999 is a manual data-entry placeholder for unknown order quantities rather than a real bulk order.
# 2. Minimum unit_price and revenue are negative. Business explanation: These represent legitimate customer returns/refunds where money went back to the customer.

# Drop rows where quantity_sold == 9999 because they are placeholder errors that artificially inflate total sales volume; keep negative revenues since returns are valid transactions
df = df[df["quantity_sold"] != 9999]


# ==========================================
# EXERCISE 7: Save
# ==========================================
print("\n--- Exercise 7: Save & Verify ---")
df.to_csv("data/clean_sales.csv", index=False)

# Reload without parse_dates (order_date comes back as object/text)
df_reload_text = pd.read_csv("data/clean_sales.csv")
print("\nReloaded without parse_dates:")
print(df_reload_text.info())

# Reload with parse_dates so order_date is properly recognized as datetime64
df_reload_dates = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print("\nReloaded with parse_dates:")
print(df_reload_dates.info())
