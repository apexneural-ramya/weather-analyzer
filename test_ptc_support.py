#!/usr/bin/env python3
"""Test if Programmatic Tool Calling (PTC) is supported"""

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

models_to_test = [
    "claude-3-5-sonnet-20240620",
    "claude-3-5-sonnet-20241022",
    "claude-3-opus-20240229",
]

print("="*80)
print("TESTING PROGRAMMATIC TOOL CALLING (PTC) SUPPORT")
print("="*80)

# Define a tool with PTC enabled
ptc_tools = [
    {
        "name": "test_tool",
        "description": "A test tool for PTC",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"}
            },
            "required": ["query"]
        },
        "allowed_callers": ["code_execution_20250825"]
    },
    {
        "type": "code_execution_20250825",
        "name": "code_execution"
    }
]

print("\nTesting PTC support for each model...\n")

for model in models_to_test:
    try:
        print(f"Testing: {model:40s} ... ", end="", flush=True)
        response = client.beta.messages.create(
            model=model,
            max_tokens=100,
            tools=ptc_tools,
            messages=[{"role": "user", "content": "Hello"}],
            betas=["advanced-tool-use-2025-11-20"]
        )
        print("[SUCCESS] PTC SUPPORTED!")
    except anthropic.NotFoundError:
        print("[ERROR] Model not found")
    except anthropic.BadRequestError as e:
        if "allowed_callers" in str(e):
            print("[ERROR] PTC not supported")
        else:
            print(f"[ERROR] Error: {str(e)[:50]}")
    except Exception as e:
        print(f"[ERROR] Error: {str(e)[:50]}")

print("\n" + "="*80)
print("RECOMMENDATION")
print("="*80)
print("\nFor PTC support, use: claude-3-5-sonnet-20240620")
print("If that model is not available, PTC may not be supported in your account yet.")
print("\n" + "="*80)

