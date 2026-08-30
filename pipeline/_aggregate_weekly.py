import pandas as pd
import os

IN_PATH = os.path.join("data", "processed", "step2_outliers_handled.csv")
OUT_PATH = os.path.join("data", "processed", "weekly_aggregated.csv")

df = pd.read_csv(IN_PATH)
df["Transaction Date"] = pd.to_datetime(df["Transaction Date"])
print("Loaded shape:", df.shape)

# Anchor to the Monday of each week
df["Week"] = df["Transaction Date"].dt.to_period("W").apply(lambda r: r.start_time)

# Group by Week + Category + Location (Location added to split online vs in-store demand)
weekly = df.groupby(["Week", "Category", "Location"])["Quantity"].sum().reset_index()
weekly = weekly.rename(columns={"Quantity": "Total_Quantity"})
print("Weekly shape (before trim):", weekly.shape)

# Trim partial edge weeks
first_week = weekly["Week"].min()
last_week = weekly["Week"].max()

# Expected drop = however many (Category, Location) groups actually exist in the edge weeks.
# Not every group is guaranteed to have data in a sparse edge week, so we count actual
# rows present rather than assuming a fixed formula (e.g. 2 * n_categories).
expected_drop = (
    weekly[weekly["Week"] == first_week].shape[0] +
    weekly[weekly["Week"] == last_week].shape[0]
)

before = weekly.shape[0]
weekly = weekly[(weekly["Week"] != first_week) & (weekly["Week"] != last_week)]
after = weekly.shape[0]

if before - after != expected_drop:
    print(f"⚠️ Warning: expected to drop {expected_drop} rows, actually dropped {before - after}")
else:
    print(f"Dropped {before - after} rows (partial edge weeks) — as expected")

print("Weekly shape (after trim):", weekly.shape)
print("Week range:", weekly["Week"].min(), "to", weekly["Week"].max())

weekly.to_csv(OUT_PATH, index=False)
print("Saved:", OUT_PATH)