from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from app.database.database import Base

class ModelMetadata(Base):
    __tablename__ = "model_metadata"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(255), nullable=False)
    model_version = Column(String(50), nullable=False, unique=True)
    classifier_algorithm = Column(String(100), nullable=False)
    regressor_algorithm = Column(String(100), nullable=False)
    training_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    dataset_samples = Column(Integer, nullable=False)
    features_list = Column(JSON, nullable=False)
    
    # Classification Metrics
    accuracy = Column(Float, nullable=False)
    precision_macro = Column(Float, nullable=False)
    recall_macro = Column(Float, nullable=False)
    f1_macro = Column(Float, nullable=False)
    confusion_matrix = Column(JSON, nullable=False)
    
    # Regression Metrics
    mae = Column(Float, nullable=False)
    mse = Column(Float, nullable=False)
    rmse = Column(Float, nullable=False)
    r2_score = Column(Float, nullable=False)
    
    feature_importances = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
