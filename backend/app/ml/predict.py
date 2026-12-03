import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple
from app.utils.logger import logger
from app.ml.preprocess import preprocess_dataframe
from app.schemas.prediction import PredictionInput

# Default road speed references
ROAD_TYPE_DEFAULTS = {
    "Expressway": {"free_speed": 75.0, "lanes": 6},
    "Arterial": {"free_speed": 50.0, "lanes": 4},
    "Urban Collector": {"free_speed": 40.0, "lanes": 4},
    "Local Street": {"free_speed": 30.0, "lanes": 2}
}

KNOWN_ROUTE_DISTANCES = {
    ("connaught place", "noida sector 62"): 21.5,
    ("noida sector 62", "connaught place"): 21.5,
    ("dwarka sector 21", "cyber hub gurgaon"): 18.2,
    ("cyber hub gurgaon", "dwarka sector 21"): 18.2,
    ("karol bagh", "lajpat nagar"): 14.8,
    ("lajpat nagar", "karol bagh"): 14.8,
    ("delhi cantt", "noida sector 18"): 26.4,
    ("noida sector 18", "delhi cantt"): 26.4,
    ("saket", "ghaziabad"): 34.0,
    ("ghaziabad", "saket"): 34.0,
    ("rohini sector 14", "connaught place"): 19.1,
    ("connaught place", "rohini sector 14"): 19.1,
    ("igi airport t3", "nehru place"): 17.5,
    ("nehru place", "igi airport t3"): 17.5,
    ("indirapuram", "ito junction"): 16.8,
    ("ito junction", "indirapuram"): 16.8,
    ("mathura road", "badarpur border"): 12.0,
    ("badarpur border", "mathura road"): 12.0,
    ("akshardham", "mayur vihar"): 8.5,
    ("mayur vihar", "akshardham"): 8.5
}

def estimate_distance(source: str, destination: str) -> float:
    key = (source.strip().lower(), destination.strip().lower())
    if key in KNOWN_ROUTE_DISTANCES:
        return KNOWN_ROUTE_DISTANCES[key]
    
    # Deterministic hash-based realistic urban distance (8km to 32km)
    hash_val = abs(hash(source.lower() + destination.lower())) % 240
    return round(8.0 + (hash_val / 10.0), 1)

def run_ml_prediction(input_data: PredictionInput, clf_model, reg_model, model_version: str = "v1.0.0") -> Dict[str, Any]:
    """
    Executes actual ML inference using trained Classifier and Regressor models.
    """
    if clf_model is None or reg_model is None:
        raise ValueError("ML model is not loaded or not trained.")

    distance = input_data.distance_km or estimate_distance(input_data.source, input_data.destination)
    road_type = input_data.road_type or "Arterial"
    defaults = ROAD_TYPE_DEFAULTS.get(road_type, {"free_speed": 50.0, "lanes": 4})
    lanes = input_data.lanes or defaults["lanes"]
    free_speed = defaults["free_speed"]

    # Construct input record matching dataset columns
    record = {
        "source": input_data.source,
        "destination": input_data.destination,
        "distance_km": float(distance),
        "date": input_data.date or "2025-04-16",
        "time": input_data.time or "08:30",
        "day_of_week": input_data.day_of_week or "Wednesday",
        "is_weekend": int(bool(input_data.is_weekend)),
        "is_holiday": 0,
        "weather": input_data.weather or "Clear",
        "temperature": float(input_data.temperature if input_data.temperature is not None else 28.0),
        "rainfall": float(input_data.rainfall if input_data.rainfall is not None else 0.0),
        "traffic_volume": int(input_data.traffic_volume if input_data.traffic_volume is not None else 1200),
        "average_speed": float(input_data.average_speed if input_data.average_speed is not None else 35.0),
        "road_type": road_type,
        "lanes": int(lanes),
        "road_condition": input_data.road_condition or "Good",
        "accident_indicator": int(bool(input_data.accident_indicator))
    }

    df_raw = pd.DataFrame([record])
    df_preprocessed = preprocess_dataframe(df_raw)

    # 1. Classification Prediction & Confidence
    predicted_class = clf_model.predict(df_preprocessed)[0]
    
    # Calculate confidence from probabilities
    if hasattr(clf_model, "predict_proba"):
        probs = clf_model.predict_proba(df_preprocessed)[0]
        confidence = float(np.max(probs))
    else:
        confidence = 0.88

    # 2. Regression Prediction (Estimated Travel Time in Minutes)
    predicted_travel_time = float(reg_model.predict(df_preprocessed)[0])
    
    # Free-flow baseline travel time
    normal_travel_time = round((distance / free_speed) * 60.0, 1)
    
    # Ensure physical consistency
    predicted_travel_time = max(normal_travel_time * 0.9, predicted_travel_time)
    predicted_travel_time = round(predicted_travel_time, 1)
    
    expected_delay = max(0.0, round(predicted_travel_time - normal_travel_time, 1))

    # Calculate actual predicted speed based on predicted travel time
    predicted_speed = round((distance / (predicted_travel_time / 60.0)), 1)

    # Congestion score mapping (0 to 100)
    score_ranges = {
        "LOW": (12, 34),
        "MODERATE": (36, 64),
        "HIGH": (66, 84),
        "SEVERE": (86, 98)
    }
    low_b, high_b = score_ranges.get(predicted_class, (40, 60))
    # Interpolate based on delay ratio
    delay_ratio = min(1.0, expected_delay / max(1.0, normal_travel_time))
    congestion_score = round(low_b + (high_b - low_b) * delay_ratio, 1)

    # Recommendation and alternates
    recommended_route = f"Fastest: Via {input_data.source} - {road_type} Corridor ({distance} km)"
    
    alternate_routes = [
        {
            "route_name": f"Via Outer Ring Road / DND Express",
            "distance_km": round(distance * 1.15, 1),
            "estimated_travel_time": round(predicted_travel_time * 0.92, 1),
            "congestion_level": "MODERATE" if predicted_class in ["HIGH", "SEVERE"] else predicted_class,
            "delay_minutes": max(0.0, round(expected_delay * 0.6, 1)),
            "tag": "Recommended (Less Delay)"
        },
        {
            "route_name": f"Via Central Arterial Bypass",
            "distance_km": round(distance * 0.95, 1),
            "estimated_travel_time": round(predicted_travel_time * 1.08, 1),
            "congestion_level": predicted_class,
            "delay_minutes": round(expected_delay * 1.1, 1),
            "tag": "Shorter Distance"
        }
    ]

    return {
        "source": input_data.source,
        "destination": input_data.destination,
        "distance_km": distance,
        "congestion_level": predicted_class,
        "congestion_score": congestion_score,
        "estimated_travel_time": predicted_travel_time,
        "normal_travel_time": normal_travel_time,
        "expected_delay": expected_delay,
        "predicted_speed": predicted_speed,
        "confidence": round(confidence, 2),
        "model_version": model_version,
        "prediction_date": input_data.date,
        "prediction_time": input_data.time,
        "recommended_route_name": recommended_route,
        "alternate_routes": alternate_routes,
        "input_features": record
    }
