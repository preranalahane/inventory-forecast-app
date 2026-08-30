import pandas as pd
import os

RAW_PATH = os.path.join("data", "raw", "retail_store_sales.csv")
CLEAN_PATH = os.path.join("data", "processed", "step1_cleaned.csv")

df = pd.read_csv(RAW_PATH)
print("Raw shape:", df.shape)

df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], format="%Y-%m-%d")

mask = df["Price Per Unit"].isnull() & df["Total Spent"].notnull() & df["Quantity"].notnull() & (df["Quantity"] != 0)
print("Rows fixed (Price Per Unit recovered):", mask.sum())
df.loc[mask, "Price Per Unit"] = df.loc[mask, "Total Spent"] / df.loc[mask, "Quantity"]

before = df.shape[0]
df = df.dropna(subset=["Quantity", "Total Spent"])
print(f"Dropped {before - df.shape[0]} unrecoverable rows")

df["Item"] = df["Item"].fillna("Unknown Item")
df["Discount Applied"] = df["Discount Applied"].fillna("Unknown")

df.to_csv(CLEAN_PATH, index=False)
print("Saved cleaned data to:", CLEAN_PATH)
print("Final shape:", df.shape)