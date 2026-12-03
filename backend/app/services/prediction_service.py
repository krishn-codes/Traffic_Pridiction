from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_, and_
from fastapi import HTTPException, status
from app.models.user import User
from app.models.prediction import Prediction
from app.schemas.prediction import PredictionInput, PredictionResponse, PredictionFilter, PredictionListResponse
from app.ml.model_loader import model_manager
from app.ml.predict import run_ml_prediction
from app.utils.logger import logger

def predict_traffic(db: Session, input_data: PredictionInput, user: Optional[User] = None) -> Dict[str, Any]:
    if not model_manager.is_loaded:
        model_manager.reload()
        if not model_manager.is_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="ML model is not trained. Train the model before requesting predictions using `python -m app.ml.train`."
            )

    # Perform inference through trained ML pipeline
    pred_result = run_ml_prediction(
        input_data=input_data,
        clf_model=model_manager.clf_model,
        reg_model=model_manager.reg_model,
        model_version=model_manager.metadata.get("model_version", "v1.0.0")
    )

    # Save prediction to DB
    user_id = user.id if user else None
    new_prediction = Prediction(
        user_id=user_id,
        source=pred_result["source"],
        destination=pred_result["destination"],
        distance_km=pred_result["distance_km"],
        prediction_date=pred_result["prediction_date"],
        prediction_time=pred_result["prediction_time"],
        day_of_week=input_data.day_of_week or "Wednesday",
        is_weekend=bool(input_data.is_weekend),
        weather=input_data.weather or "Clear",
        temperature=float(input_data.temperature if input_data.temperature is not None else 28.0),
        traffic_volume=int(input_data.traffic_volume if input_data.traffic_volume is not None else 1200),
        average_speed=float(input_data.average_speed if input_data.average_speed is not None else 35.0),
        road_condition=input_data.road_condition or "Good",
        road_type=input_data.road_type or "Arterial",
        lanes=int(input_data.lanes or 4),
        accident_indicator=bool(input_data.accident_indicator),
        input_features=pred_result["input_features"],
        congestion_level=pred_result["congestion_level"],
        congestion_score=pred_result["congestion_score"],
        estimated_travel_time=pred_result["estimated_travel_time"],
        actual_travel_time=None,
        expected_delay=pred_result["expected_delay"],
        predicted_speed=pred_result["predicted_speed"],
        confidence=pred_result["confidence"],
        model_version=pred_result["model_version"]
    )
    db.add(new_prediction)
    db.commit()
    db.refresh(new_prediction)

    pred_result["id"] = new_prediction.id
    pred_result["created_at"] = new_prediction.created_at
    return pred_result

def get_predictions_history(db: Session, filters: PredictionFilter, user: Optional[User] = None) -> PredictionListResponse:
    query = db.query(Prediction)
    
    if filters.search:
        s = f"%{filters.search}%"
        query = query.filter(or_(Prediction.source.ilike(s), Prediction.destination.ilike(s)))
        
    if filters.congestion_level and filters.congestion_level.upper() != "ALL":
        query = query.filter(Prediction.congestion_level == filters.congestion_level.upper())
        
    if filters.start_date:
        query = query.filter(Prediction.prediction_date >= filters.start_date)
        
    if filters.end_date:
        query = query.filter(Prediction.prediction_date <= filters.end_date)

    total = query.count()
    offset = (filters.page - 1) * filters.limit
    items = query.order_by(desc(Prediction.created_at)).offset(offset).limit(filters.limit).all()

    # Calculate pages
    pages = (total + filters.limit - 1) // filters.limit if total > 0 else 1

    formatted_items = []
    for item in items:
        # Calculate normal travel time
        normal_t = round((item.distance_km / 50.0) * 60.0, 1)
        formatted_items.append(
            PredictionResponse(
                id=item.id,
                source=item.source,
                destination=item.destination,
                distance_km=item.distance_km,
                congestion_level=item.congestion_level,
                congestion_score=item.congestion_score,
                estimated_travel_time=item.estimated_travel_time,
                normal_travel_time=normal_t,
                expected_delay=item.expected_delay,
                predicted_speed=item.predicted_speed,
                confidence=item.confidence,
                model_version=item.model_version,
                prediction_date=item.prediction_date,
                prediction_time=item.prediction_time,
                recommended_route_name=f"Via {item.source} Express",
                created_at=item.created_at
            )
        )

    return PredictionListResponse(
        total=total,
        page=filters.page,
        limit=filters.limit,
        pages=pages,
        items=formatted_items
    )

def get_prediction_by_id(db: Session, pred_id: int) -> Prediction:
    pred = db.query(Prediction).filter(Prediction.id == pred_id).first()
    if not pred:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prediction with ID {pred_id} not found."
        )
    return pred

def delete_prediction_by_id(db: Session, pred_id: int) -> bool:
    pred = db.query(Prediction).filter(Prediction.id == pred_id).first()
    if not pred:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prediction with ID {pred_id} not found."
        )
    db.delete(pred)
    db.commit()
    return True
