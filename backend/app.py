from flask import Flask, request, jsonify
from flask_cors import CORS
from model_loader import load_model, load_feature_columns
from feature_builder import build_next_week_features, load_history

app = Flask(__name__)
CORS(app)

model = load_model()
feature_cols = load_feature_columns()
history_df = load_history()

VALID_CATEGORIES = sorted(history_df["Category"].unique().tolist())
VALID_LOCATIONS = sorted(history_df["Location"].unique().tolist())

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()

    if not data or "category" not in data or "location" not in data:
        return jsonify({"error": "Request must include 'category' and 'location' fields"}), 400

    category = data["category"]
    location = data["location"]

    if category not in VALID_CATEGORIES:
        return jsonify({"error": f"Unknown category: '{category}'", "valid_categories": VALID_CATEGORIES}), 400
    if location not in VALID_LOCATIONS:
        return jsonify({"error": f"Unknown location: '{location}'", "valid_locations": VALID_LOCATIONS}), 400

    try:
        X_next, next_week, last_week = build_next_week_features(category, location, feature_cols, history_df)
        pred = model.predict(X_next)[0]

        return jsonify({
            "category": category,
            "location": location,
            "based_on_week": str(last_week.date()),
            "forecast_week": str(next_week.date()),
            "predicted_quantity": round(float(pred), 1)
        })
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/categories", methods=["GET"])
def categories():
    return jsonify({"categories": VALID_CATEGORIES})

@app.route("/locations", methods=["GET"])
def locations():
    return jsonify({"locations": VALID_LOCATIONS})

if __name__ == "__main__":
    app.run(debug=True, port=5000)