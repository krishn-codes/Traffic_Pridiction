from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.analytics import AnalyticsOverviewResponse
from app.services.analytics_service import get_analytics_overview

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/overview", response_model=AnalyticsOverviewResponse)
def get_analytics_data(db: Session = Depends(get_db)):
    """
    Returns aggregated analytics metrics for congestion trends, hourly patterns, and top corridors.
    """
    return get_analytics_overview(db)
