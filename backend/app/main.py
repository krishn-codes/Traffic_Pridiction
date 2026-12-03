import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.database import engine, SessionLocal, Base
from app.database.init_db import init_db
from app.ml.model_loader import model_manager
from app.ml.train import train_models
from app.utils.logger import logger

# Import API routers
from app.api.auth import router as auth_router
from app.api.prediction import router as prediction_router
from app.api.traffic import router as traffic_router
from app.api.history import router as history_router
from app.api.analytics import router as analytics_router
from app.api.model import router as model_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing TrafficAI Backend Services...")
    
    # 1. Initialize SQLite / Postgres Database tables and initial seed data
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()

    # 2. Check if ML models are trained; if not, run initial training
    clf_path = os.path.join(settings.MODEL_DIR, "traffic_classifier.joblib")
    reg_path = os.path.join(settings.MODEL_DIR, "travel_time_regressor.joblib")
    if not (os.path.exists(clf_path) and os.path.exists(reg_path)):
        logger.info("ML models not detected. Executing initial training pipeline...")
        train_models()
    
    model_manager.reload()
    logger.info(f"TrafficAI Backend Ready. Model Status: {'Loaded' if model_manager.is_loaded else 'Pending'}")
    
    yield
    
    logger.info("TrafficAI Backend shutting down.")

app = FastAPI(
    title="TrafficAI API",
    description="Production-grade AI-powered Traffic Congestion & Travel Time Prediction Platform API",
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(prediction_router, prefix=settings.API_V1_STR)
app.include_router(traffic_router, prefix=settings.API_V1_STR)
app.include_router(history_router, prefix=settings.API_V1_STR)
app.include_router(analytics_router, prefix=settings.API_V1_STR)
app.include_router(model_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "service": "TrafficAI API Engine",
        "version": settings.VERSION,
        "status": "online",
        "model_loaded": model_manager.is_loaded,
        "docs": "/docs"
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "ml_model": "loaded" if model_manager.is_loaded else "unloaded"
    }
