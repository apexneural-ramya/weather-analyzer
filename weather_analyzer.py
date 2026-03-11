#!/usr/bin/env python3
"""Weather Data Analyzer - Traditional Tool Calling"""

import time
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import anthropic
from anthropic.types import TextBlock, ToolUseBlock
from utils.weather_api import get_weather_data, get_historical_average, get_extreme_weather_threshold
from utils.visualize import visualize

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables from .env file in script directory
script_dir = Path(__file__).parent
env_path = script_dir / '.env'
load_dotenv(dotenv_path=env_path)

# Get API key and validate
api_key = os.getenv('ANTHROPIC_API_KEY')
if not api_key:
    print("Error: ANTHROPIC_API_KEY not found in environment variables")
    print("Please set your API key in the .env file")
    sys.exit(1)

MODEL = "claude-sonnet-4-5-20250929"
client = anthropic.Anthropic(api_key=api_key)
viz = visualize(auto_show=True)

# Tool definitions
tools = [
    {
        "name": "get_weather_data",
        "description": "Returns daily weather data for a city within a date range. Each record includes temperature (F), humidity (%), wind speed (mph), condition (sunny/cloudy/rainy/snowy), precipitation (inches), and pressure (mb). Maximum 365 days per request.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City name (e.g., 'New York', 'London', 'Tokyo', 'Sydney', 'Paris', 'Dubai')"
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format"
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format"
                }
            },
            "required": ["city", "start_date", "end_date"]
        }
    },
    {
        "name": "get_historical_average",
        "description": "Returns historical average weather data for a specific month in a city. Includes average temperature, humidity, wind speed, and total precipitation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City name"
                },
                "month": {
                    "type": "integer",
                    "description": "Month number (1-12)"
                }
            },
            "required": ["city", "month"]
        }
    },
    {
        "name": "get_extreme_weather_threshold",
        "description": "Returns extreme weather warning thresholds for a city. Includes heat warning temperature, cold warning temperature, and high wind warning speed.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City name"
                }
            },
            "required": ["city"]
        }
    }
]

tool_functions = {
    "get_weather_data": get_weather_data,
    "get_historical_average": get_historical_average,
    "get_extreme_weather_threshold": get_extreme_weather_threshold,
}

def run_agent(user_message: str, max_execution_time: int = 300, max_iterations: int = 50):
    """
    Run agent using traditional tool calling
    
    Args:
        user_message: The user's query
        max_execution_time: Maximum execution time in seconds (default: 5 minutes)
        max_iterations: Maximum number of API calls (default: 50)
    """
    messages = [{"role": "user", "content": user_message}]
    total_tokens = 0
    start_time = time.time()
    api_calls = 0
    iteration = 0
    rate_limit_wait_time = 60  # Wait 60 seconds for rate limit reset
    consecutive_rate_limits = 0
    max_consecutive_rate_limits = 3  # Give up after 3 consecutive rate limits
    
    while iteration < max_iterations:
        iteration += 1
        
        # Check execution time limit
        elapsed_time = time.time() - start_time
        if elapsed_time > max_execution_time:
            print(f"\n[WARNING] Maximum execution time ({max_execution_time}s) exceeded")
            return f"Execution time limit ({max_execution_time}s) exceeded. Processed {api_calls} API calls.", total_tokens, elapsed_time, api_calls
        
        try:
            print(f"\n[API Call #{api_calls + 1}] Sending request... (Elapsed: {elapsed_time:.1f}s)")
            response = client.messages.create(
                model=MODEL,
                max_tokens=4000,
                tools=tools,
                messages=messages
            )
            
            # Reset consecutive rate limit counter on success
            consecutive_rate_limits = 0
            
            api_calls += 1
            total_tokens += response.usage.input_tokens + response.usage.output_tokens
            print(f"[Tokens] {response.usage.input_tokens} in, {response.usage.output_tokens} out (Total: {total_tokens:,})")
            viz.capture(response)
            
            if response.stop_reason == "end_turn":
                final_response = next(
                    (block.text for block in response.content if isinstance(block, TextBlock)),
                    None
                )
                elapsed_time = time.time() - start_time
                return final_response, total_tokens, elapsed_time, api_calls
            
            if response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})
                tool_results = []
                
                for block in response.content:
                    if isinstance(block, ToolUseBlock):
                        tool_name = block.name
                        tool_input = block.input
                        
                        print(f"[Tool Call] {tool_name}({tool_input})")
                        result = tool_functions[tool_name](**tool_input)
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })
                
                messages.append({"role": "user", "content": tool_results})
            elif response.stop_reason == "max_tokens":
                print("\n[WARNING] Response truncated due to max_tokens limit")
                final_response = next(
                    (block.text for block in response.content if isinstance(block, TextBlock)),
                    "Response truncated"
                )
                elapsed_time = time.time() - start_time
                return final_response + "\n\n[Response was truncated due to length]", total_tokens, elapsed_time, api_calls
            else:
                print(f"[WARNING] Unexpected stop reason: {response.stop_reason}")
                break
                
        except anthropic.RateLimitError as e:
            consecutive_rate_limits += 1
            elapsed_time = time.time() - start_time
            
            print(f"\n[ERROR] Rate limit exceeded (attempt {consecutive_rate_limits}/{max_consecutive_rate_limits})")
            print(f"  Error: {str(e)[:200]}")
            
            if consecutive_rate_limits >= max_consecutive_rate_limits:
                print(f"[ERROR] Too many consecutive rate limit errors. Stopping.")
                return f"Rate limit exceeded {consecutive_rate_limits} times. Total tokens used: {total_tokens:,}", total_tokens, elapsed_time, api_calls
            
            # Check if we still have time
            if elapsed_time + rate_limit_wait_time > max_execution_time:
                remaining_time = max_execution_time - elapsed_time
                if remaining_time < 10:
                    print(f"[ERROR] Not enough time remaining to wait for rate limit reset")
                    return f"Rate limit exceeded but not enough time to wait. Used {total_tokens:,} tokens.", total_tokens, elapsed_time, api_calls
                wait_time = remaining_time - 5  # Leave 5 seconds buffer
            else:
                wait_time = rate_limit_wait_time
            
            print(f"Waiting {wait_time:.0f} seconds before retrying...")
            for i in range(int(wait_time), 0, -5):
                print(f"  Remaining wait time: {i}s...", end='\r')
                time.sleep(min(5, i))
            print("  Resuming...")
            continue
            
        except anthropic.APIConnectionError as e:
            elapsed_time = time.time() - start_time
            wait_time = 5
            
            print(f"\n[ERROR] Connection error: {e}")
            
            # Check if we still have time
            if elapsed_time + wait_time > max_execution_time:
                print(f"[ERROR] Not enough time remaining to retry connection")
                return f"Connection error occurred. Used {total_tokens:,} tokens.", total_tokens, elapsed_time, api_calls
            
            print(f"Waiting {wait_time} seconds before retrying...")
            time.sleep(wait_time)
            continue
            
        except anthropic.APIError as e:
            elapsed_time = time.time() - start_time
            print(f"\n[ERROR] API error: {e}")
            return f"API Error: {str(e)}", total_tokens, elapsed_time, api_calls
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            print(f"\n[ERROR] Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return f"Error: {str(e)}", total_tokens, elapsed_time, api_calls
    
    elapsed_time = time.time() - start_time
    print(f"\n[WARNING] Maximum iterations ({max_iterations}) reached")
    return f"Maximum iterations ({max_iterations}) reached. Used {total_tokens:,} tokens.", total_tokens, elapsed_time, api_calls

if __name__ == "__main__":
    query = """
    Analyze weather for ALL 11 cities (Delhi, Hyderabad, Dharamshala, Ahmedabad, Raipur, 
    New York, London, Tokyo, Sydney, Paris, Dubai) for entire year 2024.

    For each city:
    1. Fetch all 365 days of data
    2. Calculate quarterly statistics (don't output raw data)
    3. Identify top 5 extreme weather days
    4. Compare to historical averages

    Output ONLY:
    - A summary table with quarterly averages per city
    - List of extreme weather events
    - Key insights (max 5 sentences)

    DO NOT include raw daily data in output.
    """
    
    print("="*80)
    print("WEATHER DATA ANALYZER - Traditional Tool Calling")
    print("="*80)
    print(f"Max execution time: 5 minutes")
    print(f"Max iterations: 50 API calls")
    print("="*80)
    
    # Run with time and iteration limits
    result, tokens, time_taken, calls = run_agent(
        query, 
        max_execution_time=300,  # 5 minutes
        max_iterations=50        # 50 API calls max
    )
    
    print("\n" + "="*80)
    print("RESULTS")
    print("="*80)
    print(result)
    print(f"\nAPI Calls: {calls}")
    print(f"Total Tokens: {tokens:,}")
    print(f"Time Taken: {time_taken:.2f}s")

