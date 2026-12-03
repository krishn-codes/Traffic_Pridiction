import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any, List
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from app.utils.logger import logger

DAY_MAP = {
    "Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3,
    "Friday": 4, "Saturday": 5, "Sunday": 6
}

def parse_time_to_hour_float(time_str: str) -> float:
    """Parses 'HH:MM' or float string to hour float (0.0 to 23.99)."""
    try:
        if ":" in str(time_str):
            parts = str(time_str).split(":")
            return float(parts[0]) + float(parts[1]) / 60.0
        return float(time_str)
    except Exception:
        return 12.0

class CyclicFeatureTransformer(BaseEstimator, TransformerMixin):
    """Encodes hour of day and day of week as sin/cos circular coordinates."""
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        X_df = pd.DataFrame(X).copy()
        
        # Parse time to decimal hour
        if "time" in X_df.columns:
            hours = X_df["time"].apply(parse_time_to_hour_float)
        elif "hour" in X_df.columns:
            hours = X_df["hour"].astype(float)
        else:
            hours = pd.Series(12.0, index=X_df.index)

        sin_hour = np.sin(2 * np.pi * hours / 24.0)
        cos_hour = np.cos(2 * np.pi * hours / 24.0)

        # Day of week
        if "day_of_week" in X_df.columns:
            day_num = X_df["day_of_week"].map(lambda d: DAY_MAP.get(str(d).capitalize(), 2)).astype(float)
        else:
            day_num = pd.Series(2.0, index=X_df.index)

        sin_day = np.sin(2 * np.pi * day_num / 7.0)
        cos_day = np.cos(2 * np.pi * day_num / 7.0)

        X_df["sin_hour"] = sin_hour
        X_df["cos_hour"] = cos_hour
        X_df["sin_day"] = sin_day
        X_df["cos_day"] = cos_day

        return X_df

def create_feature_pipeline() -> Tuple[ColumnTransformer, List[str], List[str]]:
    """
    Creates standard Scikit-Learn preprocessing pipeline for numerical and categorical features.
    """
    categorical_features = [
        "weather",
        "road_condition",
        "road_type",
        "source",
        "destination"
    ]
    
    numeric_features = [
        "distance_km",
        "temperature",
        "rainfall",
        "traffic_volume",
        "average_speed",
        "lanes",
        "accident_indicator",
        "is_weekend",
        "sin_hour",
        "cos_hour",
        "sin_day",
        "cos_day"
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),
        ],
        remainder="drop"
    )

    return preprocessor, numeric_features, categorical_features

def preprocess_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Preprocesses and augments dataframe with engineered temporal signals."""
    df_clean = df.copy()
    
    # Handle missing values if any
    df_clean["rainfall"] = df_clean["rainfall"].fillna(0.0)
    df_clean["temperature"] = df_clean["temperature"].fillna(25.0)
    df_clean["traffic_volume"] = df_clean["traffic_volume"].fillna(df_clean["traffic_volume"].median() if len(df_clean) > 0 else 1200)
    df_clean["average_speed"] = df_clean["average_speed"].fillna(40.0)
    df_clean["accident_indicator"] = df_clean["accident_indicator"].fillna(0).astype(int)
    df_clean["is_weekend"] = df_clean["is_weekend"].fillna(0).astype(int)
    df_clean["road_condition"] = df_clean["road_condition"].fillna("Good")
    df_clean["weather"] = df_clean["weather"].fillna("Clear")
    df_clean["road_type"] = df_clean["road_type"].fillna("Arterial")

    # Cyclic time engineering
    cyclic_transformer = CyclicFeatureTransformer()
    df_transformed = cyclic_transformer.transform(df_clean)
    return df_transformed
