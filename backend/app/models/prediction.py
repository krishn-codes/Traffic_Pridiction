from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database.database import Base

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    
    # Route info
    source = Column(String(255), nullable=False, index=True)
    destination = Column(String(255), nullable=False, index=True)
    distance_km = Column(Float, nullable=False, default=15.0)
    
    # Time & Date context
    prediction_date = Column(String(50), nullable=False)
    prediction_time = Column(String(50), nullable=False)
    day_of_week = Column(String(20), nullable=False)
    is_weekend = Column(Boolean, default=False)
    
    # Weather & Road condition features
    weather = Column(String(50), nullable=False)
    temperature = Column(Float, nullable=False)
    traffic_volume = Column(Integer, nullable=False)
    average_speed = Column(Float, nullable=False)
    road_condition = Column(String(50), nullable=False)
    road_type = Column(String(50), nullable=False)
    lanes = Column(Integer, nullable=False)
    accident_indicator = Column(Boolean, default=False)
    
    # Full input raw json
    input_features = Column(JSON, nullable=True)
    
    # ML Prediction Outputs
    congestion_level = Column(String(20), nullable=False, index=True)  # LOW, MODERATE, HIGH, SEVERE
    congestion_score = Column(Float, nullable=False)  # 0 - 100
    estimated_travel_time = Column(Float, nullable=False)  # Minutes
    actual_travel_time = Column(Float, nullable=True)  # Minutes if verified
    expected_delay = Column(Float, nullable=False)  # Minutes delay
    predicted_speed = Column(Float, nullable=False)  # km/h
    confidence = Column(Float, nullable=False)  # 0.0 - 1.0 (e.g. 0.94)
    model_version = Column(String(50), nullable=False, default="v1.0.0")
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="predictions")
