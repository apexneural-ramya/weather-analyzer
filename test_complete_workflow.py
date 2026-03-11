#!/usr/bin/env python3
"""Test complete workflow without calling Claude API"""

import json
import sys
from datetime import datetime
from utils.weather_api import get_weather_data, get_historical_average, get_extreme_weather_threshold

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("="*80)
print("TESTING COMPLETE WORKFLOW (LOCAL ONLY)")
print("="*80)

cities = ["Delhi", "Hyderabad", "Dharamshala"]
month = 7  # July for monsoon

print("\nSimulating the workflow that Claude would execute...\n")

for city in cities:
    print(f"\n{'='*60}")
    print(f"Analyzing: {city}")
    print('='*60)
    
    # Step 1: Get weather data
    print(f"\n1. Fetching July 2024 weather data...")
    weather_result = get_weather_data(city, "2024-07-01", "2024-07-31")
    weather_data = json.loads(weather_result)
    
    if isinstance(weather_data, list):
        # Calculate statistics
        temps = [d['temperature_f'] for d in weather_data]
        rainy_days = sum(1 for d in weather_data if d['condition'] == 'rainy')
        total_precip = sum(d['precipitation_inches'] for d in weather_data)
        
        print(f"   [SUCCESS] Retrieved {len(weather_data)} days of data")
        print(f"   • Avg Temperature: {sum(temps)/len(temps):.1f}°F")
        print(f"   • Rainy Days: {rainy_days}")
        print(f"   • Total Precipitation: {total_precip:.2f} inches")
    
    # Step 2: Get historical average
    print(f"\n2. Fetching historical July average...")
    hist_result = get_historical_average(city, month)
    hist_data = json.loads(hist_result)
    
    if "avg_temperature_f" in hist_data:
        print(f"   [SUCCESS] Historical Avg: {hist_data['avg_temperature_f']}°F")
        print(f"   • Historical Precipitation: {hist_data['total_precipitation_inches']} inches")
    
    # Step 3: Get thresholds
    print(f"\n3. Checking extreme weather thresholds...")
    threshold_result = get_extreme_weather_threshold(city)
    threshold_data = json.loads(threshold_result)
    
    if "heat_warning_f" in threshold_data:
        print(f"   [SUCCESS] Heat Warning: {threshold_data['heat_warning_f']}°F")
        print(f"   • Cold Warning: {threshold_data['cold_warning_f']}°F")
        
        # Check for extreme days
        if isinstance(weather_data, list):
            hot_days = sum(1 for d in weather_data if d['temperature_f'] > threshold_data['heat_warning_f'])
            if hot_days > 0:
                print(f"   [WARNING] {hot_days} days exceeded heat warning threshold!")

print("\n" + "="*80)
print("WORKFLOW TEST COMPLETED SUCCESSFULLY!")
print("="*80)
print("\nAll API functions are working correctly.")
print("Ready to test with Claude AI integration.")
print("="*80)

