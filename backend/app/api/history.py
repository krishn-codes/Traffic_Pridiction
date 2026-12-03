from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.prediction import PredictionListResponse, PredictionResponse, PredictionFilter
from app.services.prediction_service import get_predictions_history, get_prediction_by_id, delete_prediction_by_id
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter(prefix="/history", tags=["Prediction History"])

@router.get("", response_model=PredictionListResponse)
def list_history(
    search: Optional[str] = Query(None, description="Search route name, source, or destination"),
    congestion_level: Optional[str] = Query(None, description="Filter by LOW, MODERATE, HIGH, SEVERE"),
    start_date: Optional[str] = Query(None, description="Filter start date YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="Filter end date YYYY-MM-DD"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves paginated, searchable, filterable prediction history records.
    """
    filters = PredictionFilter(
        search=search,
        congestion_level=congestion_level,
        start_date=start_date,
        end_date=end_date,
        page=page,
        limit=limit
    )
    return get_predictions_history(db=db, filters=filters, user=current_user)

@router.get("/{prediction_id}", response_model=PredictionResponse)
def get_history_detail(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieves single historical prediction details."""
    pred = get_prediction_by_id(db, prediction_id)
    normal_t = round((pred.distance_km / 50.0) * 60.0, 1)
    return PredictionResponse(
        id=pred.id,
        source=pred.source,
        destination=pred.destination,
        distance_km=pred.distance_km,
        congestion_level=pred.congestion_level,
        congestion_score=pred.congestion_score,
        estimated_travel_time=pred.estimated_travel_time,
        normal_travel_time=normal_t,
        expected_delay=pred.expected_delay,
        predicted_speed=pred.predicted_speed,
        confidence=pred.confidence,
        model_version=pred.model_version,
        prediction_date=pred.prediction_date,
        prediction_time=pred.prediction_time,
        recommended_route_name=f"Via {pred.source} Arterial",
        created_at=pred.created_at
    )

@router.delete("/{prediction_id}", status_code=status.HTTP_200_OK)
def remove_history_item(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Deletes historical prediction record."""
    delete_prediction_by_id(db, prediction_id)
    return {"message": f"Prediction {prediction_id} successfully removed."}
