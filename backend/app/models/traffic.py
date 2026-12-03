from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON
from app.database.database import Base

class TrafficRecord(Base):
    __tablename__ = "traffic_records"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(String(100), index=True, nullable=False)
    route_name = Column(String(255), nullable=False)
    source = Column(String(255), nullable=False)
    destination = Column(String(255), nullable=False)
    distance_km = Column(Float, nullable=False)
    
    current_speed = Column(Float, nullable=False)
    free_flow_speed = Column(Float, nullable=False, default=60.0)
    current_congestion = Column(String(20), nullable=False)  # LOW, MODERATE, HIGH, SEVERE
    congestion_score = Column(Float, nullable=False)  # 0-100
    estimated_travel_time = Column(Float, nullable=False)  # mins
    normal_travel_time = Column(Float, nullable=False)  # mins
    delay_minutes = Column(Float, nullable=False, default=0.0)
    
    coordinates = Column(JSON, nullable=False)  # Array of [lat, lng] pairs
    has_incident = Column(Boolean, default=False)
    incident_type = Column(String(100), nullable=True)  # Accident, Road Work, Construction, Lane Closure
    incident_description = Column(String(500), nullable=True)
    incident_location = Column(JSON, nullable=True)  # [lat, lng]
    
    is_live_simulated = Column(Boolean, default=True)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
