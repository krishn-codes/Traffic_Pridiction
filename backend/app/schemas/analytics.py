from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class HourlyPattern(BaseModel):
    hour: str  # e.g. "08:00", "09:00"
    congestion_score: float
    average_speed: float
    trip_count: int
    predicted_congestion: float
    actual_congestion: float

class DailyTrend(BaseModel):
    day: str  # "Mon", "Tue", etc. or "2025-04-10"
    this_week: float
    last_week: float
    average_travel_time: float

class CongestedRouteItem(BaseModel):
    rank: int
    route_name: str
    source: str
    destination: str
    congestion_level: str
    avg_delay_mins: float
    peak_hours: str

class OverviewStats(BaseModel):
    current_traffic_level: str
    current_avg_speed: float
    predicted_next_hour_congestion: str
    total_trips_analyzed: int
    on_time_arrival_rate: float
    average_city_delay_mins: float
    most_congested_corridor: str
    best_time_to_travel: str

class AnalyticsOverviewResponse(BaseModel):
    overview: OverviewStats
    hourly_trends: List[HourlyPattern]
    daily_trends: List[DailyTrend]
    top_congested_routes: List[CongestedRouteItem]
    model_accuracy_distribution: List[Dict[str, Any]]
