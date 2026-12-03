import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from app.utils.logger import logger

# Major Urban Corridors & Sample Routes
ROUTES = [
    {"source": "Connaught Place", "destination": "Noida Sector 62", "distance_km": 21.5, "road_type": "Expressway", "lanes": 6, "free_speed": 75.0},
    {"source": "Dwarka Sector 21", "destination": "Cyber Hub Gurgaon", "distance_km": 18.2, "road_type": "Expressway", "lanes": 8, "free_speed": 80.0},
    {"source": "Karol Bagh", "destination": "Lajpat Nagar", "distance_km": 14.8, "road_type": "Arterial", "lanes": 4, "free_speed": 50.0},
    {"source": "Delhi Cantt", "destination": "Noida Sector 18", "distance_km": 26.4, "road_type": "Arterial", "lanes": 6, "free_speed": 60.0},
    {"source": "Saket", "destination": "Ghaziabad", "distance_km": 34.0, "road_type": "Arterial", "lanes": 4, "free_speed": 55.0},
    {"source": "Rohini Sector 14", "destination": "Connaught Place", "distance_km": 19.1, "road_type": "Arterial", "lanes": 4, "free_speed": 50.0},
    {"source": "IGI Airport T3", "destination": "Nehru Place", "distance_km": 17.5, "road_type": "Expressway", "lanes": 6, "free_speed": 70.0},
    {"source": "Indirapuram", "destination": "ITO Junction", "distance_km": 16.8, "road_type": "Arterial", "lanes": 4, "free_speed": 45.0},
    {"source": "Mathura Road", "destination": "Badarpur Border", "distance_km": 12.0, "road_type": "Arterial", "lanes": 4, "free_speed": 45.0},
    {"source": "Akshardham", "destination": "Mayur Vihar", "distance_km": 8.5, "road_type": "Urban Collector", "lanes": 4, "free_speed": 50.0},
]

WEATHER_CONDITIONS = ["Clear", "Rain", "Fog", "Heavy Rain", "Stormy"]
ROAD_CONDITIONS = ["Good", "Fair", "Under Construction", "Damaged"]
DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def generate_traffic_dataset(num_samples: int = 6000, random_seed: int = 42) -> pd.DataFrame:
    """
    Generates a realistic traffic dataset based on urban traffic flow theory (BPR curves, weather, incidents).
    """
    np.random.seed(random_seed)
    logger.info(f"Generating realistic traffic dataset with {num_samples} samples...")

    start_date = datetime(2025, 1, 1)
    
    data = []
    for _ in range(num_samples):
        route = ROUTES[np.random.choice(len(ROUTES))]
        days_offset = np.random.randint(0, 120)
        current_date = start_date + timedelta(days=int(days_offset))
        day_of_week = DAYS_OF_WEEK[current_date.weekday()]
        is_weekend = int(current_date.weekday() >= 5)
        is_holiday = int(np.random.rand() < 0.05)

        hour = np.random.randint(0, 24)
        minute = np.random.choice([0, 15, 30, 45])
        time_str = f"{hour:02d}:{minute:02d}"
        time_decimal = hour + minute / 60.0

        # Weather simulation
        weather_probs = [0.70, 0.15, 0.08, 0.05, 0.02]
        weather = np.random.choice(WEATHER_CONDITIONS, p=weather_probs)
        
        # Temp and rain
        if weather == "Clear":
            temp = float(np.random.normal(30, 6))
            rain = 0.0
        elif weather in ["Rain", "Heavy Rain"]:
            temp = float(np.random.normal(24, 4))
            rain = float(np.random.exponential(15.0) if weather == "Heavy Rain" else np.random.exponential(4.0))
        elif weather == "Fog":
            temp = float(np.random.normal(16, 4))
            rain = 0.0
        else: # Stormy
            temp = float(np.random.normal(22, 5))
            rain = float(np.random.exponential(25.0))
        temp = max(-5.0, min(50.0, temp))

        # Road condition
        road_cond_probs = [0.65, 0.20, 0.10, 0.05]
        road_cond = np.random.choice(ROAD_CONDITIONS, p=road_cond_probs)

        # Accident probability (higher during rain, storm, poor condition, peak hours)
        base_accident_prob = 0.04
        if weather in ["Heavy Rain", "Stormy", "Fog"]:
            base_accident_prob += 0.07
        if road_cond in ["Under Construction", "Damaged"]:
            base_accident_prob += 0.05
        if (8 <= hour <= 10 or 17 <= hour <= 20):
            base_accident_prob += 0.04
        accident_indicator = int(np.random.rand() < base_accident_prob)

        # Hourly Volume curve modeling
        # Morning peak: 8-10 AM, Evening peak: 17-20 PM
        if 8 <= hour <= 10:
            peak_factor = 0.90 + np.random.uniform(-0.1, 0.1)
        elif 17 <= hour <= 20:
            peak_factor = 0.95 + np.random.uniform(-0.1, 0.1)
        elif 11 <= hour <= 16:
            peak_factor = 0.60 + np.random.uniform(-0.1, 0.1)
        elif 21 <= hour <= 23:
            peak_factor = 0.40 + np.random.uniform(-0.1, 0.1)
        else:  # Night
            peak_factor = 0.15 + np.random.uniform(-0.05, 0.05)

        if is_weekend:
            # Weekends have afternoon/evening leisure peaks instead of early morning rush
            peak_factor = peak_factor * 0.75
            if 14 <= hour <= 21:
                peak_factor += 0.20

        # Capacity calculation: ~1800 vehicles/lane/hour for Expressway, ~1200 for Arterial, ~900 for Urban Collector
        lane_capacity = 1800 if route["road_type"] == "Expressway" else (1200 if route["road_type"] == "Arterial" else 900)
        total_capacity = route["lanes"] * lane_capacity
        
        # Effective capacity reduced by road works or weather
        effective_capacity = total_capacity
        if road_cond == "Under Construction":
            effective_capacity *= 0.65
        elif road_cond == "Damaged":
            effective_capacity *= 0.80
        if accident_indicator:
            effective_capacity *= 0.50

        # Traffic volume per hour
        base_volume = int(total_capacity * peak_factor * np.random.uniform(0.85, 1.15))
        traffic_volume = max(100, min(int(total_capacity * 1.4), base_volume))

        # Volume-Capacity Ratio (V/C)
        vc_ratio = traffic_volume / max(1.0, effective_capacity)

        # Speed calculation via Bureau of Public Roads (BPR) function:
        # Speed = Free_Speed / (1 + alpha * (V/C)^beta)
        free_speed = route["free_speed"]
        if weather in ["Rain", "Fog"]:
            free_speed *= 0.85
        elif weather in ["Heavy Rain", "Stormy"]:
            free_speed *= 0.70

        alpha = 0.6
        beta = 3.5
        speed_factor = 1.0 / (1.0 + alpha * (vc_ratio ** beta))
        speed_noise = np.random.normal(1.0, 0.06)
        actual_speed = float(np.clip(free_speed * speed_factor * speed_noise, 6.0, free_speed + 5.0))

        # Determine Congestion Level and Score
        if actual_speed >= (free_speed * 0.75) and vc_ratio < 0.55:
            congestion_level = "LOW"
            congestion_score = float(np.clip(np.random.uniform(10, 32), 5, 35))
        elif actual_speed >= (free_speed * 0.50) and vc_ratio < 0.80:
            congestion_level = "MODERATE"
            congestion_score = float(np.clip(np.random.uniform(36, 62), 35, 65))
        elif actual_speed >= (free_speed * 0.28) and vc_ratio < 1.05:
            congestion_level = "HIGH"
            congestion_score = float(np.clip(np.random.uniform(66, 85), 65, 88))
        else:
            congestion_level = "SEVERE"
            congestion_score = float(np.clip(np.random.uniform(86, 99), 85, 100))

        # Travel Time calculation: (Distance / Speed) * 60 + intersection delays
        distance = route["distance_km"]
        normal_travel_time = float((distance / route["free_speed"]) * 60.0)
        
        # Real-world travel time with minor intersection delays & stop-and-go variance
        intersection_delay = float(np.random.uniform(1.0, 4.0)) if route["road_type"] != "Expressway" else float(np.random.uniform(0.5, 1.5))
        actual_travel_time = float(round((distance / actual_speed) * 60.0 + intersection_delay, 1))
        expected_delay = float(max(0.0, round(actual_travel_time - normal_travel_time, 1)))

        data.append({
            "source": route["source"],
            "destination": route["destination"],
            "distance_km": distance,
            "date": current_date.strftime("%Y-%m-%d"),
            "time": time_str,
            "hour": hour,
            "time_decimal": round(time_decimal, 2),
            "day_of_week": day_of_week,
            "is_weekend": is_weekend,
            "is_holiday": is_holiday,
            "weather": weather,
            "temperature": round(temp, 1),
            "rainfall": round(rain, 1),
            "traffic_volume": traffic_volume,
            "average_speed": round(actual_speed, 1),
            "road_type": route["road_type"],
            "lanes": route["lanes"],
            "road_condition": road_cond,
            "accident_indicator": accident_indicator,
            "normal_travel_time": round(normal_travel_time, 1),
            "travel_time_mins": round(actual_travel_time, 1),
            "expected_delay": round(expected_delay, 1),
            "congestion_score": round(congestion_score, 1),
            "congestion_level": congestion_level
        })

    df = pd.DataFrame(data)
    logger.info(f"Dataset generated successfully with shape: {df.shape}")
    return df

def save_default_dataset(output_path: str = "./data/raw/traffic_dataset.csv"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df = generate_traffic_dataset(num_samples=7500)
    df.to_csv(output_path, index=False)
    logger.info(f"Saved dataset to {output_path}")
    return df

if __name__ == "__main__":
    save_default_dataset()
