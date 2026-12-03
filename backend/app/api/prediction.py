from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.prediction import PredictionInput, PredictionResponse
from app.services.prediction_service import predict_traffic
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter(prefix="/predictions", tags=["Predictions"])

@router.post("/predict", response_model=PredictionResponse)
def make_prediction(
    input_data: PredictionInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Executes Machine Learning inference on the input traffic features to predict
    congestion level, estimated travel time, delay, and speed.
    """
    result = predict_traffic(db=db, input_data=input_data, user=current_user)
    return result
