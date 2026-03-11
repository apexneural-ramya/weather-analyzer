import json
import random
from datetime import datetime, timedelta
from typing import List, Dict

# Mock weather database
CITIES = {
    "new_york": {"lat": 40.7128, "lon": -74.0060, "timezone": "America/New_York"},
    "london": {"lat": 51.5074, "lon": -0.1278, "timezone": "Europe/London"},
    "tokyo": {"lat": 35.6762, "lon": 139.6503, "timezone": "Asia/Tokyo"},
    "sydney": {"lat": -33.8688, "lon": 151.2093, "timezone": "Australia/Sydney"},
    "paris": {"lat": 48.8566, "lon": 2.3522, "timezone": "Europe/Paris"},
    "dubai": {"lat": 25.2048, "lon": 55.2708, "timezone": "Asia/Dubai"},
    # Indian cities
    "delhi": {"lat": 28.7041, "lon": 77.1025, "timezone": "Asia/Kolkata"},
    "dharamshala": {"lat": 32.2190, "lon": 76.3234, "timezone": "Asia/Kolkata"},
    "hyderabad": {"lat": 17.3850, "lon": 78.4867, "timezone": "Asia/Kolkata"},
    "ahmedabad": {"lat": 23.0225, "lon": 72.5714, "timezone": "Asia/Kolkata"},
    "raipur": {"lat": 21.2514, "lon": 81.6296, "timezone": "Asia/Kolkata"},
}

def _generate_weather_data(city: str, date: datetime) -> Dict:
    """Generate realistic mock weather data"""
    city_lower = city.lower().replace(" ", "_")
    
    # Base temperatures by city (realistic ranges in Fahrenheit)
    base_temps = {
        "new_york": {"winter": 35, "spring": 55, "summer": 80, "fall": 60},
        "london": {"winter": 45, "spring": 55, "summer": 68, "fall": 55},
        "tokyo": {"winter": 45, "spring": 60, "summer": 82, "fall": 65},
        "sydney": {"winter": 60, "spring": 68, "summer": 78, "fall": 70},
        "paris": {"winter": 42, "spring": 57, "summer": 72, "fall": 57},
        "dubai": {"winter": 75, "spring": 85, "summer": 105, "fall": 88},
        # Indian cities (realistic temperatures)
        "delhi": {"winter": 57, "spring": 86, "summer": 95, "fall": 82},  # Hot summers, cool winters
        "dharamshala": {"winter": 48, "spring": 68, "summer": 77, "fall": 64},  # Hill station - cooler
        "hyderabad": {"winter": 75, "spring": 90, "summer": 95, "fall": 82},  # Hot year-round
        "ahmedabad": {"winter": 70, "spring": 93, "summer": 99, "fall": 86},  # Very hot, dry climate
        "raipur": {"winter": 72, "spring": 95, "summer": 97, "fall": 84},  # Hot and humid
    }
    
    # Determine season (for northern hemisphere and India)
    month = date.month
    if month in [12, 1, 2]:
        season = "winter"
    elif month in [3, 4, 5]:
        season = "spring"
    elif month in [6, 7, 8]:
        season = "summer"  # Monsoon season for India
    else:
        season = "fall"
    
    base_temp = base_temps.get(city_lower, base_temps["new_york"])[season]
    
    # Add daily variation
    temp = base_temp + random.uniform(-10, 10)
    
    # Indian cities have different humidity patterns
    if city_lower in ["delhi", "dharamshala", "hyderabad", "ahmedabad", "raipur"]:
        # Higher humidity during monsoon (summer months)
        if season == "summer":
            humidity = random.randint(60, 95)  # Monsoon season
        else:
            humidity = random.randint(20, 60)  # Dry season
    else:
        humidity = random.randint(30, 90)
    
    wind_speed = random.uniform(0, 25)
    
    # Weather conditions based on temperature, humidity, and season
    # Special monsoon logic for Indian cities
    if city_lower in ["delhi", "dharamshala", "hyderabad", "ahmedabad", "raipur"] and season == "summer":
        # Monsoon season - more rain
        if random.random() > 0.4:  # 60% chance of rain during monsoon
            condition = "rainy"
            precipitation = random.uniform(0.5, 4.0)
        else:
            condition = "cloudy"
            precipitation = random.uniform(0, 0.3)
    elif humidity > 70 and random.random() > 0.5:
        condition = "rainy"
        precipitation = random.uniform(0.1, 2.0)
    elif temp < 32 and humidity > 60:
        condition = "snowy"
        precipitation = random.uniform(0.5, 4.0)
    elif random.random() > 0.7:
        condition = "cloudy"
        precipitation = 0
    else:
        condition = "sunny"
        precipitation = 0
    
    return {
        "date": date.strftime("%Y-%m-%d"),
        "temperature_f": round(temp, 1),
        "humidity_percent": humidity,
        "wind_speed_mph": round(wind_speed, 1),
        "condition": condition,
        "precipitation_inches": round(precipitation, 2),
        "pressure_mb": random.randint(980, 1030),
    }

def get_weather_data(city: str, start_date: str, end_date: str) -> str:
    """
    Get weather data for a city within a date range.
    Returns JSON array of daily weather records.
    """
    city_lower = city.lower().replace(" ", "_")
    
    if city_lower not in CITIES:
        return json.dumps({"error": f"City '{city}' not found. Available cities: {', '.join(CITIES.keys())}"})
    
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        return json.dumps({"error": "Invalid date format. Use YYYY-MM-DD"})
    
    if (end - start).days > 365:
        return json.dumps({"error": "Date range cannot exceed 365 days"})
    
    weather_records = []
    current = start
    
    while current <= end:
        weather_records.append(_generate_weather_data(city, current))
        current += timedelta(days=1)
    
    print(f"[API] Fetched {len(weather_records)} weather records for {city}")
    return json.dumps(weather_records)

def get_historical_average(city: str, month: int) -> str:
    """
    Get historical average weather for a specific month.
    Returns average temperature, precipitation, etc.
    """
    city_lower = city.lower().replace(" ", "_")
    
    if city_lower not in CITIES:
        return json.dumps({"error": f"City '{city}' not found"})
    
    if not 1 <= month <= 12:
        return json.dumps({"error": "Month must be between 1 and 12"})
    
    # Generate 30 days of data for the month and calculate averages
    year = 2023
    start_date = datetime(year, month, 1)
    
    if month == 12:
        end_date = datetime(year, month, 31)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(days=1)
    
    records = []
    current = start_date
    while current <= end_date:
        records.append(_generate_weather_data(city, current))
        current += timedelta(days=1)
    
    avg_temp = sum(r["temperature_f"] for r in records) / len(records)
    avg_humidity = sum(r["humidity_percent"] for r in records) / len(records)
    avg_wind = sum(r["wind_speed_mph"] for r in records) / len(records)
    total_precip = sum(r["precipitation_inches"] for r in records)
    
    result = {
        "city": city,
        "month": month,
        "avg_temperature_f": round(avg_temp, 1),
        "avg_humidity_percent": round(avg_humidity, 1),
        "avg_wind_speed_mph": round(avg_wind, 1),
        "total_precipitation_inches": round(total_precip, 2),
        "days_analyzed": len(records)
    }
    
    print(f"[API] Retrieved historical averages for {city}, month {month}")
    return json.dumps(result)

def get_extreme_weather_threshold(city: str) -> str:
    """
    Get the extreme weather thresholds for a city.
    Returns temperature and wind speed thresholds.
    """
    city_lower = city.lower().replace(" ", "_")
    
    if city_lower not in CITIES:
        return json.dumps({"error": f"City '{city}' not found"})
    
    # Define thresholds based on typical city climates
    thresholds = {
        "new_york": {"heat_warning_f": 90, "cold_warning_f": 20, "wind_warning_mph": 30},
        "london": {"heat_warning_f": 80, "cold_warning_f": 32, "wind_warning_mph": 35},
        "tokyo": {"heat_warning_f": 95, "cold_warning_f": 30, "wind_warning_mph": 40},
        "sydney": {"heat_warning_f": 95, "cold_warning_f": 45, "wind_warning_mph": 35},
        "paris": {"heat_warning_f": 85, "cold_warning_f": 28, "wind_warning_mph": 30},
        "dubai": {"heat_warning_f": 115, "cold_warning_f": 60, "wind_warning_mph": 40},
        # Indian cities thresholds
        "delhi": {"heat_warning_f": 110, "cold_warning_f": 40, "wind_warning_mph": 35},  # Extreme heat, cool winters
        "dharamshala": {"heat_warning_f": 90, "cold_warning_f": 35, "wind_warning_mph": 30},  # Hill station - moderate
        "hyderabad": {"heat_warning_f": 108, "cold_warning_f": 60, "wind_warning_mph": 35},  # Very hot
        "ahmedabad": {"heat_warning_f": 113, "cold_warning_f": 55, "wind_warning_mph": 40},  # Extreme heat
        "raipur": {"heat_warning_f": 110, "cold_warning_f": 60, "wind_warning_mph": 35},  # Hot and humid
    }
    
    result = {
        "city": city,
        **thresholds.get(city_lower, thresholds["new_york"])
    }
    
    print(f"[API] Retrieved extreme weather thresholds for {city}")
    return json.dumps(result)