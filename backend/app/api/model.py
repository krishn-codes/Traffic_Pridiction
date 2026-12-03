from fastapi import APIRouter
from app.schemas.model import ModelInfoResponse, ClassificationMetrics, RegressionMetrics, FeatureImportance
from app.ml.model_loader import model_manager

router = APIRouter(prefix="/model", tags=["Model Information"])

@router.get("/info", response_model=ModelInfoResponse)
def get_model_information():
    """
    Returns verified Machine Learning model metadata, training date, feature list,
    and genuine evaluation metrics (Accuracy, F1, MAE, R², Confusion Matrix).
    """
    if not model_manager.is_loaded:
        model_manager.reload()

    meta = model_manager.metadata or {}
    clf_m = meta.get("classification_metrics")
    reg_m = meta.get("regression_metrics")
    feats = meta.get("feature_importances", [])

    return ModelInfoResponse(
        model_name=meta.get("model_name", "TrafficAI Smart City Flow Predictor"),
        model_version=meta.get("model_version", "v1.0.0"),
        is_trained=model_manager.is_loaded,
        status="Active & Ready" if model_manager.is_loaded else "Not Trained",
        classifier_algorithm=meta.get("classifier_algorithm", "RandomForestClassifier"),
        regressor_algorithm=meta.get("regressor_algorithm", "RandomForestRegressor"),
        training_date=meta.get("training_date"),
        dataset_samples=meta.get("dataset_samples", 0),
        features_list=meta.get("features_list", []),
        classification_metrics=ClassificationMetrics(**clf_m) if clf_m else None,
        regression_metrics=RegressionMetrics(**reg_m) if reg_m else None,
        feature_importances=[FeatureImportance(**f) for f in feats] if feats else None,
        pipeline_steps=meta.get("pipeline_steps", [])
    )
