#!/usr/bin/env python3
"""Simple test to verify tool calling works with your API key"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import anthropic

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

client = anthropic.Anthropic(api_key=api_key)

MODEL = "claude-3-5-sonnet-20240620"  # Update if needed

print("="*80)
print("TESTING SIMPLE TOOL CALLING")
print("="*80)

# Define a simple test tool
tools = [
    {
        "name": "get_temperature",
        "description": "Get the temperature for a city",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name"}
            },
            "required": ["city"]
        }
    }
]

print(f"\nUsing model: {MODEL}")
print("Sending a simple request with tool...\n")

try:
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        tools=tools,
        messages=[{"role": "user", "content": "What's the temperature in Delhi?"}]
    )
    
    print(f"[SUCCESS] Tool calling works!")
    print(f"  Stop reason: {response.stop_reason}")
    print(f"  Tokens used: {response.usage.input_tokens} in, {response.usage.output_tokens} out")
    
    if response.stop_reason == "tool_use":
        print(f"\n[SUCCESS] Model wants to use a tool!")
        for block in response.content:
            if hasattr(block, 'name'):
                print(f"  Tool: {block.name}")
                print(f"  Input: {block.input}")
    
except Exception as e:
    print(f"[ERROR] Error: {e}")

print("\n" + "="*80)

