import pickle
import os

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")

def load_model():
    model_path = os.path.join(MODEL_DIR, "rf_model.pkl")
    with open(model_path, "rb") as f:
        model = pickle.load(f)
    return model

def load_feature_columns():
    features_path = os.path.join(MODEL_DIR, "feature_columns.pkl")
    with open(features_path, "rb") as f:
        feature_cols = pickle.load(f)
    return feature_cols