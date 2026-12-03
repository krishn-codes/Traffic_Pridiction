import os
import json
import joblib
import pandas as pd
from app.config import settings
from app.utils.logger import logger
from app.ml.preprocess import preprocess_dataframe

def evaluate_saved_models():
    """Evaluates the saved models and logs formatted evaluation summary."""
    meta_path = os.path.join(settings.MODEL_DIR, "model_meta.json")
    if not os.path.exists(meta_path):
        logger.error("No model metadata found. Please train the model first with `python -m app.ml.train`.")
        return None

    with open(meta_path, "r") as f:
        meta = json.load(f)

    print("\n=======================================================")
    print("           TRAFFICAI MODEL EVALUATION REPORT           ")
    print("=======================================================")
    print(f"Model Name:        {meta.get('model_name')}")
    print(f"Model Version:     {meta.get('model_version')}")
    print(f"Training Date:     {meta.get('training_date')}")
    print(f"Dataset Size:      {meta.get('dataset_samples')} samples")
    print(f"Classifier:        {meta.get('classifier_algorithm')}")
    print(f"Regressor:         {meta.get('regressor_algorithm')}")
    print("-------------------------------------------------------")
    print("CLASSIFICATION METRICS:")
    clf = meta.get("classification_metrics", {})
    print(f"  - Accuracy:         {clf.get('accuracy', 0):.4f} ({clf.get('accuracy', 0)*100:.2f}%)")
    print(f"  - Macro Precision:  {clf.get('precision_macro', 0):.4f}")
    print(f"  - Macro Recall:     {clf.get('recall_macro', 0):.4f}")
    print(f"  - Macro F1-Score:   {clf.get('f1_macro', 0):.4f}")
    print("\nConfusion Matrix (LOW | MODERATE | HIGH | SEVERE):")
    for row in clf.get("confusion_matrix", []):
        print("  ", row)
    print("-------------------------------------------------------")
    print("REGRESSION METRICS:")
    reg = meta.get("regression_metrics", {})
    print(f"  - Mean Absolute Error (MAE): {reg.get('mae', 0):.2f} minutes")
    print(f"  - Root Mean Squared Error (RMSE): {reg.get('rmse', 0):.2f} minutes")
    print(f"  - R² Score:                  {reg.get('r2_score', 0):.4f}")
    print("=======================================================\n")
    return meta

if __name__ == "__main__":
    evaluate_saved_models()
