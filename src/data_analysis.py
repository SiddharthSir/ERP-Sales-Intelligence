import pandas as pd

# Load ERP sales data
df = pd.read_csv("data/sales_data.csv")

# Display first 5 records
print(df.head())
print("Dataset dimensions:", df.shape)
# print(df.info())
# print(df.isnull().sum())
# print(df[df["ItemCode"].isnull()])
# print("Duplicate rows:", df.duplicated().sum())

print(df[df.duplicated(keep=False)])
clean_df = df.drop_duplicates()
# Check missing values after removing duplicates
print("\nMissing values:")
print(clean_df.isnull().sum())
print("Original records:", len(df))
print("Records after cleaning:", len(clean_df))
print(clean_df.loc[
    clean_df["ItemCode"].isnull(),
    ["DocNum", "CustomerCode", "ItemName", "Region", "Quantity", "UnitPrice"]
])
# Check existing ItemName and ItemCode combinations
item_mapping = clean_df.loc[
    clean_df["ItemCode"].notnull(),
    ["ItemName", "ItemCode"]
].drop_duplicates()

print(item_mapping.to_string(index=False))
# Fill missing ItemCodes using ItemName mapping
item_lookup = item_mapping.set_index("ItemName")["ItemCode"]

clean_df["ItemCode"] = clean_df["ItemCode"].fillna(
    clean_df["ItemName"].map(item_lookup)
)

print("Missing ItemCodes after correction:", clean_df["ItemCode"].isnull().sum())
# Investigate missing Region values
print(clean_df.loc[
    clean_df["Region"].isnull(),
    ["CustomerCode", "CustomerName"]
])

# Investigate missing Discount values
print(clean_df.loc[
    clean_df["Discount"].isnull(),
    ["DocNum", "ItemName", "SalesAmount"]
    
])

# Fill missing Regions using customer mapping
region_lookup = (
    clean_df.dropna(subset=["Region"])
    .drop_duplicates(subset=["CustomerCode"])
    .set_index("CustomerCode")["Region"]
)

clean_df["Region"] = clean_df["Region"].fillna(
    clean_df["CustomerCode"].map(region_lookup)
)

# Fill missing Discounts (assuming blank means 0%)
clean_df["Discount"] = clean_df["Discount"].fillna(0)

# Final data quality check
print("\nFinal missing values:")
print(clean_df.isnull().sum())

print("\nFinal record count:", len(clean_df))

# Convert DocDate into datetime format
clean_df["DocDate"] = pd.to_datetime(clean_df["DocDate"])

# Calculate profit
clean_df["Profit"] = clean_df["SalesAmount"] - clean_df["CostAmount"]

# Calculate profit margin percentage
clean_df["ProfitMargin"] = (
    clean_df["Profit"] / clean_df["SalesAmount"]
) * 100

# Display results
print("\nSales and Profit Analysis:")
print(clean_df[
    ["DocNum", "DocDate", "SalesAmount", "CostAmount", "Profit", "ProfitMargin"]
].head())

# Overall business performance
print("\nTotal Sales:", clean_df["SalesAmount"].sum())
print("Total Cost:", clean_df["CostAmount"].sum())
print("Total Profit:", clean_df["Profit"].sum())

# Regional sales and profit analysis
region_analysis = (
    clean_df.groupby("Region")
    .agg(
        Total_Sales=("SalesAmount", "sum"),
        Total_Cost=("CostAmount", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Quantity=("Quantity", "sum")
    )
    .reset_index()
)

# Calculate regional profit margin
region_analysis["Profit_Margin"] = (
    region_analysis["Total_Profit"] /
    region_analysis["Total_Sales"]
) * 100

# Sort regions by total sales
region_analysis = region_analysis.sort_values(
    by="Total_Sales",
    ascending=False
)

print("\nRegional Performance:")
print(region_analysis.to_string(index=False))

# Customer sales and profit analysis
customer_analysis = (
    clean_df.groupby(["CustomerCode", "CustomerName"])
    .agg(
        Total_Sales=("SalesAmount", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Orders=("DocNum", "nunique")
    )
    .reset_index()
)

# Rank customers by sales
customer_analysis = customer_analysis.sort_values(
    by="Total_Sales",
    ascending=False
)

print("\nTop 10 Customers:")
print(customer_analysis.head(10).to_string(index=False))

# Product sales and profit analysis
product_analysis = (
    clean_df.groupby(["ItemCode", "ItemName"])
    .agg(
        Total_Sales=("SalesAmount", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Quantity=("Quantity", "sum")
    )
    .reset_index()
)

# Rank products by sales
product_analysis = product_analysis.sort_values(
    by="Total_Sales",
    ascending=False
)

print("\nProduct Performance:")
print(product_analysis.to_string(index=False))

# Monthly sales and profit analysis
clean_df["Month"] = clean_df["DocDate"].dt.to_period("M")

monthly_analysis = (
    clean_df.groupby("Month")
    .agg(
        Total_Sales=("SalesAmount", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Orders=("DocNum", "nunique")
    )
    .reset_index()
)

monthly_analysis["Month"] = monthly_analysis["Month"].astype(str)

print("\nMonthly Performance:")
print(monthly_analysis.to_string(index=False))

# Export cleaned data and analysis reports
clean_df.to_csv("reports/cleaned_sales_data.csv", index=False)

region_analysis.to_csv("reports/regional_analysis.csv", index=False)

customer_analysis.to_csv("reports/customer_analysis.csv", index=False)

product_analysis.to_csv("reports/product_analysis.csv", index=False)

monthly_analysis.to_csv("reports/monthly_analysis.csv", index=False)

print("\nAll reports exported successfully!")



