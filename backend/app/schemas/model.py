from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ClassificationMetrics(BaseModel):
    accuracy: float
    precision_macro: float
    recall_macro: float
    f1_macro: float
    confusion_matrix: List[List[int]]
    classes: List[str]

class RegressionMetrics(BaseModel):
    mae: float
    mse: float
    rmse: float
    r2_score: float

class FeatureImportance(BaseModel):
    feature: str
    importance: float

class ModelInfoResponse(BaseModel):
    model_name: str
    model_version: str
    is_trained: bool
    status: str
    classifier_algorithm: str
    regressor_algorithm: str
    training_date: Optional[datetime] = None
    dataset_samples: int
    features_list: List[str]
    classification_metrics: Optional[ClassificationMetrics] = None
    regression_metrics: Optional[RegressionMetrics] = None
    feature_importances: Optional[List[FeatureImportance]] = None
    pipeline_steps: List[str]
