import os
import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.database.database import Base, engine, SessionLocal
from app.models.user import User
from app.models.prediction import Prediction
from app.models.traffic import TrafficRecord
from app.models.model_metadata import ModelMetadata
from app.utils.security import get_password_hash
from app.utils.logger import logger

# Real Delhi-NCR coordinates for authentic interactive Leaflet maps
SAMPLE_LIVE_ROUTES = [
    {
        "route_id": "route-delhi-noida",
        "route_name": "NH-24 (Akshardham -> Noida Sector 62)",
        "source": "Akshardham",
        "destination": "Noida Sector 62",
        "distance_km": 14.5,
        "current_speed": 22.0,
        "free_flow_speed": 60.0,
        "current_congestion": "HIGH",
        "congestion_score": 76.0,
        "estimated_travel_time": 39.5,
        "normal_travel_time": 14.5,
        "delay_minutes": 25.0,
        "coordinates": [
            [28.6127, 77.2773],
            [28.6189, 77.2954],
            [28.6255, 77.3242],
            [28.6280, 77.3650],
            [28.6289, 77.3750]
        ],
        "has_incident": True,
        "incident_type": "Accident & Breakdown",
        "incident_description": "2-vehicle collision on express lane near Mayur Vihar phase 2. Left lane obstructed.",
        "incident_location": [28.6189, 77.2954]
    },
    {
        "route_id": "route-cp-noida",
        "route_name": "Connaught Place -> Noida Sector 62 (via DND Flyway)",
        "source": "Connaught Place",
        "destination": "Noida Sector 62",
        "distance_km": 21.5,
        "current_speed": 42.0,
        "free_flow_speed": 75.0,
        "current_congestion": "MODERATE",
        "congestion_score": 52.0,
        "estimated_travel_time": 30.7,
        "normal_travel_time": 17.2,
        "delay_minutes": 13.5,
        "coordinates": [
            [28.6304, 77.2177],
            [28.6139, 77.2295],
            [28.5833, 77.2500],
            [28.5684, 77.2890],
            [28.5780, 77.3200],
            [28.6289, 77.3750]
        ],
        "has_incident": False
    },
    {
        "route_id": "route-dwarka-gurgaon",
        "route_name": "Dwarka Expressway -> Cyber Hub Gurgaon",
        "source": "Dwarka Sector 21",
        "destination": "Cyber Hub Gurgaon",
        "distance_km": 18.2,
        "current_speed": 58.0,
        "free_flow_speed": 80.0,
        "current_congestion": "LOW",
        "congestion_score": 24.0,
        "estimated_travel_time": 18.8,
        "normal_travel_time": 13.6,
        "delay_minutes": 5.2,
        "coordinates": [
            [28.5524, 77.0583],
            [28.5250, 77.0500],
            [28.4980, 77.0650],
            [28.4950, 77.0890]
        ],
        "has_incident": False
    },
    {
        "route_id": "route-karolbagh-lajpat",
        "route_name": "Karol Bagh -> Lajpat Nagar Ring Road",
        "source": "Karol Bagh",
        "destination": "Lajpat Nagar",
        "distance_km": 14.8,
        "current_speed": 18.0,
        "free_flow_speed": 50.0,
        "current_congestion": "HIGH",
        "congestion_score": 78.0,
        "estimated_travel_time": 49.3,
        "normal_travel_time": 17.8,
        "delay_minutes": 31.5,
        "coordinates": [
            [28.6517, 77.1906],
            [28.6300, 77.2000],
            [28.6000, 77.2100],
            [28.5700, 77.2300],
            [28.5677, 77.2433]
        ],
        "has_incident": True,
        "incident_type": "Road Construction",
        "incident_description": "Drainage repair work near Moolchand flyover. Speed reduced to 15 km/h.",
        "incident_location": [28.5700, 77.2300]
    },
    {
        "route_id": "route-mathura-bypass",
        "route_name": "Mathura Road Bypass -> Badarpur Border",
        "source": "Mathura Road",
        "destination": "Badarpur Border",
        "distance_km": 12.0,
        "current_speed": 11.0,
        "free_flow_speed": 50.0,
        "current_congestion": "SEVERE",
        "congestion_score": 92.0,
        "estimated_travel_time": 65.4,
        "normal_travel_time": 14.4,
        "delay_minutes": 51.0,
        "coordinates": [
            [28.5500, 77.2700],
            [28.5300, 77.2850],
            [28.5050, 77.3000],
            [28.4870, 77.3050]
        ],
        "has_incident": True,
        "incident_type": "Heavy Vehicle Breakdown",
        "incident_description": "Multi-axle container truck stranded across 2 central lanes.",
        "incident_location": [28.5300, 77.2850]
    },
    {
        "route_id": "route-airport-nehruplace",
        "route_name": "IGI Airport T3 -> Nehru Place (via RTR Flyover)",
        "source": "IGI Airport T3",
        "destination": "Nehru Place",
        "distance_km": 17.5,
        "current_speed": 48.0,
        "free_flow_speed": 70.0,
        "current_congestion": "MODERATE",
        "congestion_score": 45.0,
        "estimated_travel_time": 21.8,
        "normal_travel_time": 15.0,
        "delay_minutes": 6.8,
        "coordinates": [
            [28.5562, 77.1000],
            [28.5600, 77.1400],
            [28.5550, 77.1900],
            [28.5494, 77.2528]
        ],
        "has_incident": False
    }
]

def init_db(db: Session):
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized.")

    # 1. Create Default Demo User if not exists
    user = db.query(User).filter(User.email == "krishna@example.com").first()
    if not user:
        user = User(
            full_name="Krishna Sharma",
            email="krishna@example.com",
            hashed_password=get_password_hash("trafficai123"),
            is_active=True,
            is_superuser=True,
            preferred_unit="km",
            preferred_theme="dark"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"Default user created: krishna@example.com (Password: trafficai123)")

    # 2. Seed Simulated Live Traffic Routes
    db.query(TrafficRecord).delete()
    for route in SAMPLE_LIVE_ROUTES:
        t_rec = TrafficRecord(
            route_id=route["route_id"],
            route_name=route["route_name"],
            source=route["source"],
            destination=route["destination"],
            distance_km=route["distance_km"],
            current_speed=route["current_speed"],
            free_flow_speed=route["free_speed"] if "free_speed" in route else route.get("free_flow_speed", 60.0),
            current_congestion=route["current_congestion"],
            congestion_score=route["congestion_score"],
            estimated_travel_time=route["estimated_travel_time"],
            normal_travel_time=route["normal_travel_time"],
            delay_minutes=route["delay_minutes"],
            coordinates=route["coordinates"],
            has_incident=route["has_incident"],
            incident_type=route.get("incident_type"),
            incident_description=route.get("incident_description"),
            incident_location=route.get("incident_location"),
            is_live_simulated=True,
            recorded_at=datetime.now(timezone.utc)
        )
        db.add(t_rec)

    # 3. Seed Sample Historical Prediction Entries for the User
    if db.query(Prediction).count() == 0:
        sample_preds = [
            {
                "source": "Connaught Place",
                "destination": "Noida Sector 62",
                "distance_km": 21.5,
                "prediction_date": "2025-04-16",
                "prediction_time": "08:00 AM",
                "day_of_week": "Wednesday",
                "weather": "Clear",
                "temperature": 31.0,
                "traffic_volume": 3200,
                "average_speed": 18.0,
                "road_condition": "Good",
                "road_type": "Expressway",
                "lanes": 6,
                "accident_indicator": False,
                "congestion_level": "HIGH",
                "congestion_score": 72.0,
                "estimated_travel_time": 72.0,
                "actual_travel_time": 68.0,
                "expected_delay": 27.0,
                "predicted_speed": 18.0,
                "confidence": 0.91,
                "model_version": "v1.0.0"
            },
            {
                "source": "Dwarka",
                "destination": "Gurgaon",
                "distance_km": 18.2,
                "prediction_date": "2025-04-15",
                "prediction_time": "06:45 PM",
                "day_of_week": "Tuesday",
                "weather": "Rain",
                "temperature": 24.0,
                "traffic_volume": 2800,
                "average_speed": 20.0,
                "road_condition": "Fair",
                "road_type": "Expressway",
                "lanes": 8,
                "accident_indicator": True,
                "congestion_level": "SEVERE",
                "congestion_score": 88.0,
                "estimated_travel_time": 55.0,
                "actual_travel_time": 58.0,
                "expected_delay": 41.4,
                "predicted_speed": 19.8,
                "confidence": 0.82,
                "model_version": "v1.0.0"
            },
            {
                "source": "Karol Bagh",
                "destination": "Lajpat Nagar",
                "distance_km": 14.8,
                "prediction_date": "2025-04-15",
                "prediction_time": "12:30 PM",
                "day_of_week": "Tuesday",
                "weather": "Clear",
                "temperature": 32.0,
                "traffic_volume": 1400,
                "average_speed": 22.0,
                "road_condition": "Good",
                "road_type": "Arterial",
                "lanes": 4,
                "accident_indicator": False,
                "congestion_level": "MODERATE",
                "congestion_score": 58.0,
                "estimated_travel_time": 41.0,
                "actual_travel_time": 39.0,
                "expected_delay": 23.2,
                "predicted_speed": 21.6,
                "confidence": 0.91,
                "model_version": "v1.0.0"
            },
            {
                "source": "Delhi Cantt",
                "destination": "Noida",
                "distance_km": 26.4,
                "prediction_date": "2025-04-14",
                "prediction_time": "05:15 AM",
                "day_of_week": "Monday",
                "weather": "Fog",
                "temperature": 16.0,
                "traffic_volume": 600,
                "average_speed": 55.0,
                "road_condition": "Good",
                "road_type": "Arterial",
                "lanes": 6,
                "accident_indicator": False,
                "congestion_level": "LOW",
                "congestion_score": 22.0,
                "estimated_travel_time": 28.0,
                "actual_travel_time": 29.0,
                "expected_delay": 1.6,
                "predicted_speed": 56.5,
                "confidence": 0.96,
                "model_version": "v1.0.0"
            },
            {
                "source": "Saket",
                "destination": "Ghaziabad",
                "distance_km": 34.0,
                "prediction_date": "2025-04-13",
                "prediction_time": "07:40 PM",
                "day_of_week": "Sunday",
                "weather": "Clear",
                "temperature": 29.0,
                "traffic_volume": 2200,
                "average_speed": 35.0,
                "road_condition": "Good",
                "road_type": "Arterial",
                "lanes": 4,
                "accident_indicator": False,
                "congestion_level": "MODERATE",
                "congestion_score": 48.0,
                "estimated_travel_time": 46.0,
                "actual_travel_time": 48.0,
                "expected_delay": 8.9,
                "predicted_speed": 44.3,
                "confidence": 0.88,
                "model_version": "v1.0.0"
            },
            {
                "source": "Rohini",
                "destination": "Connaught Place",
                "distance_km": 19.1,
                "prediction_date": "2025-04-12",
                "prediction_time": "09:20 AM",
                "day_of_week": "Saturday",
                "weather": "Clear",
                "temperature": 28.0,
                "traffic_volume": 2000,
                "average_speed": 29.0,
                "road_condition": "Good",
                "road_type": "Arterial",
                "lanes": 4,
                "accident_indicator": False,
                "congestion_level": "MODERATE",
                "congestion_score": 44.0,
                "estimated_travel_time": 39.0,
                "actual_travel_time": 37.0,
                "expected_delay": 16.0,
                "predicted_speed": 29.4,
                "confidence": 0.93,
                "model_version": "v1.0.0"
            }
        ]

        for p in sample_preds:
            db_p = Prediction(
                user_id=user.id,
                source=p["source"],
                destination=p["destination"],
                distance_km=p["distance_km"],
                prediction_date=p["prediction_date"],
                prediction_time=p["prediction_time"],
                day_of_week=p["day_of_week"],
                is_weekend=(p["day_of_week"] in ["Saturday", "Sunday"]),
                weather=p["weather"],
                temperature=p["temperature"],
                traffic_volume=p["traffic_volume"],
                average_speed=p["average_speed"],
                road_condition=p["road_condition"],
                road_type=p["road_type"],
                lanes=p["lanes"],
                accident_indicator=p["accident_indicator"],
                congestion_level=p["congestion_level"],
                congestion_score=p["congestion_score"],
                estimated_travel_time=p["estimated_travel_time"],
                actual_travel_time=p["actual_travel_time"],
                expected_delay=p["expected_delay"],
                predicted_speed=p["predicted_speed"],
                confidence=p["confidence"],
                model_version=p["model_version"],
                created_at=datetime.now(timezone.utc) - timedelta(days=2)
            )
            db.add(db_p)

    db.commit()
    logger.info("Database seeded with default user, live routes, and sample history.")

if __name__ == "__main__":
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()
