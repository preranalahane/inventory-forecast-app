import pandas as pd
import os

CLEAN_PATH = os.path.join("data", "processed", "step1_cleaned.csv")

df = pd.read_csv(CLEAN_PATH)
print("Loaded shape:", df.shape)

# IQR bounds on Total Spent (transaction level)
Q1 = df["Total Spent"].quantile(0.25)
Q3 = df["Total Spent"].quantile(0.75)
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

df["is_total_spent_outlier"] = (df["Total Spent"] < lower) | (df["Total Spent"] > upper)

n_outliers = df["is_total_spent_outlier"].sum()
print(f"Total Spent outliers flagged: {n_outliers} ({round(100*n_outliers/len(df), 2)}%)")
print("Decision: kept as-is (legitimate large transactions, not errors) — flag added for documentation only")

OUT_PATH = os.path.join("data", "processed", "step2_outliers_handled.csv")
df.to_csv(OUT_PATH, index=False)
print("Saved:", OUT_PATH)