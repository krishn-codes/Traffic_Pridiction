from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.traffic import TrafficRecord
from app.schemas.traffic import LiveTrafficSummary, RouteSegment, IncidentDetail
from app.database.init_db import SAMPLE_LIVE_ROUTES

def get_live_traffic_data(db: Session) -> LiveTrafficSummary:
    records = db.query(TrafficRecord).all()
    if not records:
        # Fallback to in-memory sample routes
        records_data = SAMPLE_LIVE_ROUTES
    else:
        records_data = [
            {
                "route_id": r.route_id,
                "route_name": r.route_name,
                "source": r.source,
                "destination": r.destination,
                "distance_km": r.distance_km,
                "current_speed": r.current_speed,
                "free_flow_speed": r.free_flow_speed,
                "current_congestion": r.current_congestion,
                "congestion_score": r.congestion_score,
                "estimated_travel_time": r.estimated_travel_time,
                "delay_minutes": r.delay_minutes,
                "coordinates": r.coordinates,
                "has_incident": r.has_incident,
                "incident_type": r.incident_type,
                "incident_description": r.incident_description,
                "incident_location": r.incident_location,
            }
            for r in records
        ]

    routes: List[RouteSegment] = []
    incidents: List[IncidentDetail] = []
    total_speed = 0.0
    active_incidents = 0
    congested_count = 0

    for r in records_data:
        total_speed += r["current_speed"]
        if r["current_congestion"] in ["HIGH", "SEVERE"]:
            congested_count += 1

        incident_obj = None
        if r.get("has_incident"):
            active_incidents += 1
            incident_obj = IncidentDetail(
                id=f"inc-{r['route_id']}",
                type=r.get("incident_type") or "Accident",
                severity="Critical" if r["current_congestion"] == "SEVERE" else "Medium",
                location_name=r.get("route_name"),
                coordinates=r.get("incident_location") or r["coordinates"][0],
                description=r.get("incident_description") or "Traffic incident reported on route.",
                reported_time="15 mins ago",
                impact_delay_mins=r.get("delay_minutes", 10.0)
            )
            incidents.append(incident_obj)

        routes.append(
            RouteSegment(
                id=r["route_id"],
                name=r["route_name"],
                source=r["source"],
                destination=r["destination"],
                distance_km=r["distance_km"],
                current_speed=r["current_speed"],
                free_flow_speed=r.get("free_flow_speed", 60.0),
                congestion_level=r["current_congestion"],
                congestion_score=r["congestion_score"],
                estimated_travel_time=r["estimated_travel_time"],
                delay_minutes=r.get("delay_minutes", 0.0),
                coordinates=r["coordinates"],
                has_incident=r.get("has_incident", False),
                incident_details=incident_obj
            )
        )

    avg_speed = round(total_speed / max(1, len(records_data)), 1)
    overall_level = "MODERATE" if avg_speed > 30 else ("HIGH" if avg_speed > 20 else "SEVERE")

    return LiveTrafficSummary(
        city="Delhi-NCR Metropolitan Area",
        overall_congestion_level=overall_level,
        average_speed_kmh=avg_speed,
        active_incidents_count=active_incidents,
        congested_corridors_count=congested_count,
        last_updated=datetime.now(timezone.utc),
        data_source_mode="SIMULATED_LIVE_TELEMETRY",
        routes=routes,
        incidents=incidents
    )

def get_route_by_id(db: Session, route_id: str) -> Optional[RouteSegment]:
    summary = get_live_traffic_data(db)
    for r in summary.routes:
        if r.id == route_id:
            return r
    return None
