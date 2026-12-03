from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class PredictionInput(BaseModel):
    source: str = Field(..., min_length=2, max_length=255, examples=["Connaught Place", "Dwarka Sector 21"])
    destination: str = Field(..., min_length=2, max_length=255, examples=["Noida Sector 62", "Cyber Hub Gurgaon"])
    date: str = Field(..., examples=["2025-04-16", "Today"])
    time: str = Field(..., examples=["08:30", "18:00"])
    day_of_week: Optional[str] = Field("Wednesday", examples=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    is_weekend: Optional[bool] = False
    
    # Atmospheric & Traffic Conditions
    weather: Optional[str] = Field("Clear", examples=["Clear", "Rain", "Fog", "Heavy Rain", "Stormy"])
    temperature: Optional[float] = Field(28.0, ge=-20.0, le=60.0, description="Temperature in Celsius")
    rainfall: Optional[float] = Field(0.0, ge=0.0, le=200.0, description="Rainfall in mm")
    traffic_volume: Optional[int] = Field(1200, ge=50, le=10000, description="Vehicles per hour per lane")
    average_speed: Optional[float] = Field(35.0, ge=5.0, le=140.0, description="Baseline average speed in km/h")
    
    # Road Infrastructure features
    road_condition: Optional[str] = Field("Good", examples=["Good", "Fair", "Under Construction", "Damaged"])
    road_type: Optional[str] = Field("Arterial", examples=["Expressway", "Arterial", "Urban Collector", "Local Street"])
    lanes: Optional[int] = Field(4, ge=1, le=10)
    accident_indicator: Optional[bool] = Field(False, description="Whether active accident or blockage is present on route")
    distance_km: Optional[float] = Field(None, ge=0.5, le=300.0, description="Optional route distance in km")

class PredictionResponse(BaseModel):
    id: Optional[int] = None
    source: str
    destination: str
    distance_km: float
    congestion_level: str  # LOW, MODERATE, HIGH, SEVERE
    congestion_score: float  # 0 to 100
    estimated_travel_time: float  # in minutes
    normal_travel_time: float  # baseline travel time in minutes
    expected_delay: float  # in minutes
    predicted_speed: float  # km/h
    confidence: float  # 0.0 - 1.0 (e.g. 0.92)
    model_version: str
    prediction_date: str
    prediction_time: str
    recommended_route_name: Optional[str] = None
    alternate_routes: Optional[List[Dict[str, Any]]] = None
    created_at: Optional[datetime] = None

class PredictionFilter(BaseModel):
    search: Optional[str] = None
    congestion_level: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=100)

class PredictionListResponse(BaseModel):
    total: int
    page: int
    limit: int
    pages: int
    items: List[PredictionResponse]
