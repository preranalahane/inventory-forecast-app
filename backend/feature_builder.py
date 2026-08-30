import pandas as pd
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "weekly_history.csv")

def load_history():
    df = pd.read_csv(DATA_PATH)
    df["Week"] = pd.to_datetime(df["Week"])
    return df

def build_next_week_features(category, location, feature_cols, history_df=None):
    if history_df is None:
        history_df = load_history()

    history = history_df[
        (history_df["Category"] == category) & (history_df["Location"] == location)
    ].sort_values("Week")

    if history.empty:
        raise ValueError(f"No history found for category '{category}' + location '{location}'")
    if len(history) < 4:
        raise ValueError(f"Not enough history for '{category}' / '{location}' to build lag features (need at least 4 weeks)")

    last_week = history["Week"].iloc[-1]
    next_week = last_week + pd.Timedelta(weeks=1)

    row = {
        "lag_1": history["Total_Quantity"].iloc[-1],
        "lag_2": history["Total_Quantity"].iloc[-2],
        "lag_4": history["Total_Quantity"].iloc[-4],
        "rolling_mean_4": history["Total_Quantity"].iloc[-4:].mean(),
        "month": next_week.month,
        "week_of_year": next_week.isocalendar()[1],
        "year": next_week.year,
    }
    for col in feature_cols:
        if col.startswith("Category_"):
            row[col] = 1 if col == f"Category_{category}" else 0
        elif col.startswith("Location_"):
            row[col] = 1 if col == f"Location_{location}" else 0

    X_next = pd.DataFrame([row])[feature_cols]
    return X_next, next_week, last_week