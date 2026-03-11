#!/usr/bin/env python3
"""Test which Claude models are available in your account"""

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

# List of possible model names to try
models_to_test = [
    "claude-3-5-sonnet-20240620",
    "claude-3-5-sonnet-20241022",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229",
    "claude-3-haiku-20240307",
]

print("="*80)
print("TESTING AVAILABLE CLAUDE MODELS")
print("="*80)
print("\nTesting basic message creation for each model...\n")

working_models = []

for model in models_to_test:
    try:
        print(f"Testing: {model:40s} ... ", end="", flush=True)
        response = client.messages.create(
            model=model,
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print("[SUCCESS] WORKS!")
        working_models.append(model)
    except anthropic.NotFoundError:
        print("[ERROR] Not found (404)")
    except anthropic.PermissionDeniedError:
        print("[ERROR] Permission denied")
    except Exception as e:
        print(f"[ERROR] Error: {str(e)[:60]}")

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

if working_models:
    print(f"\n[SUCCESS] Found {len(working_models)} working model(s):\n")
    for model in working_models:
        print(f"  • {model}")
    
    print("\n" + "="*80)
    print("RECOMMENDED MODEL FOR YOUR PROJECT:")
    print("="*80)
    
    # Prefer 3.5 Sonnet for PTC support
    if "claude-3-5-sonnet-20240620" in working_models:
        recommended = "claude-3-5-sonnet-20240620"
    elif "claude-3-5-sonnet-20241022" in working_models:
        recommended = "claude-3-5-sonnet-20241022"
    else:
        recommended = working_models[0]
    
    print(f'\nUse this in your code:\nMODEL = "{recommended}"')
else:
    print("\n[ERROR] No working models found!")
    print("\nPlease check:")
    print("  1. Your API key is correct in .env file")
    print("  2. Your API key has necessary permissions")
    print("  3. Your account has access to Claude models")

print("\n" + "="*80)

