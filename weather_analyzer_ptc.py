#!/usr/bin/env python3
"""Weather Data Analyzer - Programmatic Tool Calling (PTC)"""

import time
import copy
import json
from dotenv import load_dotenv
import anthropic
from anthropic.types.beta import BetaTextBlock, BetaToolUseBlock
from utils.weather_api import get_weather_data, get_historical_average, get_extreme_weather_threshold
from utils.visualize import visualize

load_dotenv()

MODEL = "claude-sonnet-4-5-20250929"
client = anthropic.Anthropic()
viz = visualize(auto_show=True)

# Base tool definitions
base_tools = [
    {
        "name": "get_weather_data",
        "description": "Returns daily weather data for a city within a date range. Returns a JSON array of daily records. Each record includes temperature (F), humidity (%), wind speed (mph), condition, precipitation (inches), and pressure (mb).",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name"},
                "start_date": {"type": "string", "description": "Start date (YYYY-MM-DD)"},
                "end_date": {"type": "string", "description": "End date (YYYY-MM-DD)"}
            },
            "required": ["city", "start_date", "end_date"]
        }
    },
    {
        "name": "get_historical_average",
        "description": "Returns historical average weather for a month. Returns a JSON object with averages.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name"},
                "month": {"type": "integer", "description": "Month (1-12)"}
            },
            "required": ["city", "month"]
        }
    },
    {
        "name": "get_extreme_weather_threshold",
        "description": "Returns extreme weather thresholds for a city. Returns a JSON object with threshold values.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name"}
            },
            "required": ["city"]
        }
    }
]

# Enable PTC
ptc_tools = copy.deepcopy(base_tools)
for tool in ptc_tools:
    tool["allowed_callers"] = ["code_execution_20250825"]

ptc_tools.append({
    "type": "code_execution_20250825",
    "name": "code_execution"
})

tool_functions = {
    "get_weather_data": get_weather_data,
    "get_historical_average": get_historical_average,
    "get_extreme_weather_threshold": get_extreme_weather_threshold,
}

def run_agent_ptc(user_message: str):
    """Run agent using PTC"""
    messages = [{"role": "user", "content": user_message}]
    total_tokens = 0
    start_time = time.time()
    container_id = None
    api_calls = 0
    max_iterations = 10  # Prevent infinite loops
    
    iteration = 0
    while iteration < max_iterations:
        iteration += 1
        
        try:
            request_params = {
                "model": MODEL,
                "max_tokens": 8000,  # Increased token limit
                "tools": ptc_tools,
                "messages": messages,
                "betas": ["advanced-tool-use-2025-11-20"]
            }
            
            if container_id:
                request_params["extra_body"] = {"container": container_id}
            
            print(f"\n[API Call #{api_calls + 1}] Sending request...")
            response = client.beta.messages.create(**request_params)
            api_calls += 1
            
            # Track container
            if hasattr(response, "container") and response.container:
                container_id = response.container.id
                print(f"[Container] ID: {container_id}")
            
            total_tokens += response.usage.input_tokens + response.usage.output_tokens
            print(f"[Tokens] {response.usage.input_tokens} in, {response.usage.output_tokens} out")
            viz.capture(response)
            
            if response.stop_reason == "end_turn":
                final_response = next(
                    (block.text for block in response.content if isinstance(block, BetaTextBlock)),
                    "No text response received"
                )
                elapsed_time = time.time() - start_time
                return final_response, total_tokens, elapsed_time, api_calls
            
            if response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})
                tool_results = []
                
                for block in response.content:
                    if isinstance(block, BetaToolUseBlock):
                        tool_name = block.name
                        tool_input = block.input
                        
                        # Handle caller type
                        try:
                            caller_type = getattr(block.caller, "type", "direct") if hasattr(block, "caller") and block.caller else "direct"
                        except:
                            caller_type = "unknown"
                        
                        print(f"\n[{caller_type}] Calling: {tool_name}")
                        print(f"  Input: {tool_input}")
                        
                        # Execute the tool
                        if tool_name in tool_functions:
                            result = tool_functions[tool_name](**tool_input)
                            
                            # Show result size (don't print huge JSONs)
                            try:
                                result_data = json.loads(result)
                                if isinstance(result_data, list):
                                    print(f"  Result: Array with {len(result_data)} items")
                                else:
                                    print(f"  Result: Object with {len(result_data)} keys")
                            except:
                                print(f"  Result: {len(result)} characters")
                        else:
                            result = json.dumps({"error": f"Unknown tool: {tool_name}"})
                            print(f"  ERROR: Unknown tool")
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })
                
                messages.append({"role": "user", "content": tool_results})
            
            elif response.stop_reason == "max_tokens":
                print("\n⚠️  Response truncated due to max_tokens limit")
                final_response = next(
                    (block.text for block in response.content if isinstance(block, BetaTextBlock)),
                    "Response truncated"
                )
                elapsed_time = time.time() - start_time
                return final_response + "\n\n[Response was truncated due to length]", total_tokens, elapsed_time, api_calls
            
            else:
                print(f"\n⚠️  Unexpected stop reason: {response.stop_reason}")
                break
        
        except Exception as e:
            print(f"\n❌ Error occurred: {e}")
            import traceback
            traceback.print_exc()
            elapsed_time = time.time() - start_time
            return str(e), total_tokens, elapsed_time, api_calls
    
    elapsed_time = time.time() - start_time
    return "Max iterations reached", total_tokens, elapsed_time, api_calls

if __name__ == "__main__":
    # Optimized query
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
    print("WEATHER DATA ANALYZER - Programmatic Tool Calling (PTC)")
    print(f"Model: {MODEL}")
    print("="*80)
    
    result, tokens, time_taken, calls = run_agent_ptc(query)
    
    print("\n" + "="*80)
    print("FINAL RESULTS")
    print("="*80)
    print(result)
    print("\n" + "="*80)
    print("PERFORMANCE METRICS")
    print("="*80)
    print(f"API Calls: {calls}")
    print(f"Total Tokens: {tokens:,}")
    print(f"Time Taken: {time_taken:.2f}s")
    print(f"Tokens per second: {tokens/time_taken:.1f}")
    print("="*80)