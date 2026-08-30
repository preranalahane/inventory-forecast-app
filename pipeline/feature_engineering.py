import pandas as pd
import os

IN_PATH = os.path.join("data", "processed", "weekly_aggregated.csv")
OUT_PATH = os.path.join("data", "processed", "weekly_history.csv")

weekly = pd.read_csv(IN_PATH)
weekly["Week"] = pd.to_datetime(weekly["Week"])
print("Loaded shape:", weekly.shape)

# Sort by the full group key + Week before any lag/rolling computation
weekly = weekly.sort_values(["Category", "Location", "Week"]).reset_index(drop=True)

group_cols = ["Category", "Location"]

# Lag features — grouped by Category + Location, not Category alone
weekly["lag_1"] = weekly.groupby(group_cols)["Total_Quantity"].shift(1)
weekly["lag_2"] = weekly.groupby(group_cols)["Total_Quantity"].shift(2)
weekly["lag_4"] = weekly.groupby(group_cols)["Total_Quantity"].shift(4)

weekly["rolling_mean_4"] = weekly.groupby(group_cols)["Total_Quantity"].transform(
    lambda x: x.shift(1).rolling(window=4).mean()
)

# Drop rows with NaN lag features (start of each group's own history)
before = weekly.shape[0]
weekly = weekly.dropna().reset_index(drop=True)
print(f"Dropped {before - weekly.shape[0]} rows with incomplete lag history")

# Per-group outlier flag (computed after NaN-dropping, matching our earlier Colab order)
def get_bounds(x):
    Q1, Q3 = x.quantile(0.25), x.quantile(0.75)
    IQR = Q3 - Q1
    return Q1 - 1.5 * IQR, Q3 + 1.5 * IQR

bounds = weekly.groupby(group_cols)["Total_Quantity"].apply(get_bounds)
weekly["is_outlier"] = weekly.apply(
    lambda row: not (bounds[(row["Category"], row["Location"])][0] <= row["Total_Quantity"] <= bounds[(row["Category"], row["Location"])][1]),
    axis=1
)
print("Weekly outliers flagged:", weekly["is_outlier"].sum())

# Date features
weekly["month"] = weekly["Week"].dt.month
weekly["week_of_year"] = weekly["Week"].dt.isocalendar().week
weekly["year"] = weekly["Week"].dt.year

print("Final shape:", weekly.shape)
weekly.to_csv(OUT_PATH, index=False)
print("Saved:", OUT_PATH)