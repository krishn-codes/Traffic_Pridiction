from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.traffic import LiveTrafficSummary, RouteSegment, IncidentDetail
from app.services.traffic_service import get_live_traffic_data, get_route_by_id

router = APIRouter(prefix="/traffic", tags=["Live Traffic"])

@router.get("/live", response_model=LiveTrafficSummary)
def get_live_traffic_summary(db: Session = Depends(get_db)):
    """
    Returns city-wide simulated real-time traffic speeds, route segments, and active incidents.
    """
    return get_live_traffic_data(db)

@router.get("/routes", response_model=list[RouteSegment])
def get_monitored_routes(db: Session = Depends(get_db)):
    """Returns list of monitored arterial and expressway segments."""
    summary = get_live_traffic_data(db)
    return summary.routes

@router.get("/incidents", response_model=list[IncidentDetail])
def get_traffic_incidents(db: Session = Depends(get_db)):
    """Returns list of active real-time traffic accidents, breakdowns, and road works."""
    summary = get_live_traffic_data(db)
    return summary.incidents

@router.get("/routes/{route_id}", response_model=RouteSegment)
def get_single_route_detail(route_id: str, db: Session = Depends(get_db)):
    """Returns telemetry and geometry for a specific route."""
    route = get_route_by_id(db, route_id)
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Route '{route_id}' not found."
        )
    return route
