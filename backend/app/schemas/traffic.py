from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel

class IncidentDetail(BaseModel):
    id: str
    type: str  # Accident, Construction, Road Closure, Heavy Breakdown
    severity: str  # Low, Medium, High, Critical
    location_name: str
    coordinates: List[float]  # [lat, lng]
    description: str
    reported_time: str
    impact_delay_mins: float

class RouteSegment(BaseModel):
    id: str
    name: str
    source: str
    destination: str
    distance_km: float
    current_speed: float
    free_flow_speed: float
    congestion_level: str  # LOW, MODERATE, HIGH, SEVERE
    congestion_score: float
    estimated_travel_time: float
    delay_minutes: float
    coordinates: List[List[float]]
    has_incident: bool
    incident_details: Optional[IncidentDetail] = None

class LiveTrafficSummary(BaseModel):
    city: str
    overall_congestion_level: str
    average_speed_kmh: float
    active_incidents_count: int
    congested_corridors_count: int
    last_updated: datetime
    data_source_mode: str  # "SIMULATED_LIVE_TELEMETRY"
    routes: List[RouteSegment]
    incidents: List[IncidentDetail]
