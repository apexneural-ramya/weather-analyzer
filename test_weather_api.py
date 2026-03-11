#!/usr/bin/env python3
"""Test the weather API functions locally"""

import json
import sys

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

from utils.weather_api import get_weather_data, get_historical_average, get_extreme_weather_threshold

print("="*80)
print("TESTING WEATHER API FUNCTIONS")
print("="*80)

# Test 1: Get weather data
print("\n1. Testing get_weather_data()...")
print("-" * 40)
result = get_weather_data("Delhi", "2024-07-01", "2024-07-07")
data = json.loads(result)
if isinstance(data, list):
    print(f"[SUCCESS] Retrieved {len(data)} days of weather data")
    print(f"  Sample day: {data[0]['date']}")
    print(f"  Temperature: {data[0]['temperature_f']}°F")
    print(f"  Condition: {data[0]['condition']}")
else:
    print(f"[ERROR] {data}")

# Test 2: Get historical average
print("\n2. Testing get_historical_average()...")
print("-" * 40)
result = get_historical_average("Hyderabad", 7)
data = json.loads(result)
if "avg_temperature_f" in data:
    print(f"[SUCCESS] Retrieved historical data for July")
    print(f"  Avg Temperature: {data['avg_temperature_f']}°F")
    print(f"  Avg Humidity: {data['avg_humidity_percent']}%")
    print(f"  Total Precipitation: {data['total_precipitation_inches']} inches")
else:
    print(f"[ERROR] {data}")

# Test 3: Get extreme thresholds
print("\n3. Testing get_extreme_weather_threshold()...")
print("-" * 40)
result = get_extreme_weather_threshold("Dharamshala")
data = json.loads(result)
if "heat_warning_f" in data:
    print(f"[SUCCESS] Retrieved thresholds for Dharamshala")
    print(f"  Heat Warning: {data['heat_warning_f']}°F")
    print(f"  Cold Warning: {data['cold_warning_f']}°F")
    print(f"  Wind Warning: {data['wind_warning_mph']} mph")
else:
    print(f"[ERROR] {data}")

# Test 4: Test all Indian cities
print("\n4. Testing all Indian cities...")
print("-" * 40)
indian_cities = ["Delhi", "Dharamshala", "Hyderabad", "Ahmedabad", "Raipur"]
for city in indian_cities:
    result = get_weather_data(city, "2024-01-01", "2024-01-01")
    data = json.loads(result)
    if isinstance(data, list) and len(data) > 0:
        print(f"  [SUCCESS] {city:15s} - {data[0]['temperature_f']}°F, {data[0]['condition']}")
    else:
        print(f"  [ERROR] {city:15s} - Error")

# Test 5: Error handling
print("\n5. Testing error handling...")
print("-" * 40)
result = get_weather_data("InvalidCity", "2024-01-01", "2024-01-01")
data = json.loads(result)
if "error" in data:
    print(f"[SUCCESS] Error handling works: {data['error'][:60]}...")
else:
    print("[ERROR] Error handling not working properly")

print("\n" + "="*80)
print("ALL TESTS COMPLETED!")
print("="*80)

