import pandas as pd
import os
import pickle
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor

IN_PATH = os.path.join("data", "processed", "weekly_history.csv")
MODEL_DIR = os.path.join("backend", "model")
os.makedirs(MODEL_DIR, exist_ok=True)

weekly = pd.read_csv(IN_PATH)
weekly["Week"] = pd.to_datetime(weekly["Week"])
print("Loaded shape:", weekly.shape)

# Encode BOTH Category and Location
weekly_encoded = pd.get_dummies(weekly, columns=["Category", "Location"], drop_first=False)
weekly_encoded = weekly_encoded.sort_values("Week").reset_index(drop=True)

split_date = weekly_encoded["Week"].quantile(0.8, interpolation="nearest")
train = weekly_encoded[weekly_encoded["Week"] < split_date]
test = weekly_encoded[weekly_encoded["Week"] >= split_date]

feature_cols = [c for c in train.columns if c not in ["Week", "Total_Quantity", "is_outlier"]]
X_train, y_train = train[feature_cols], train["Total_Quantity"]
X_test, y_test = test[feature_cols], test["Total_Quantity"]

print("Train shape:", train.shape, "| Test shape:", test.shape)

baseline_mae = mean_absolute_error(y_test, test["lag_1"])
print("Baseline (naive lag_1) MAE:", round(baseline_mae, 2))

rf = RandomForestRegressor(n_estimators=200, random_state=42)
rf.fit(X_train, y_train)
rf_mae = mean_absolute_error(y_test, rf.predict(X_test))
print("Random Forest MAE:", round(rf_mae, 2))

xgb = XGBRegressor(n_estimators=200, learning_rate=0.1, max_depth=4, random_state=42)
xgb.fit(X_train, y_train)
xgb_mae = mean_absolute_error(y_test, xgb.predict(X_test))
print("XGBoost MAE:", round(xgb_mae, 2))

candidates = {"RandomForest": (rf, rf_mae), "XGBoost": (xgb, xgb_mae)}
best_name, (best_model, best_mae) = min(candidates.items(), key=lambda kv: kv[1][1])
print(f"\nSelected model: {best_name} (MAE {round(best_mae, 2)})")

with open(os.path.join(MODEL_DIR, "rf_model.pkl"), "wb") as f:
    pickle.dump(best_model, f)
with open(os.path.join(MODEL_DIR, "feature_columns.pkl"), "wb") as f:
    pickle.dump(feature_cols, f)

print("Saved best model and features to:", MODEL_DIR)