"""One-shot diagnostic: shows what key is loaded and tests it against Groq."""
import os
from pathlib import Path

from dotenv import load_dotenv

print("=" * 60)
print("DIAGNOSTIC")
print("=" * 60)

# 1. Does .env exist?
env_path = Path(".env")
print(f"\n[1] .env file exists: {env_path.exists()}")
if env_path.exists():
    raw = env_path.read_bytes()
    print(f"    Size: {len(raw)} bytes")
    print(f"    First 3 bytes (hex): {raw[:3].hex()}")
    if raw[:3] == b'\xef\xbb\xbf':
        print("    [!] BOM detected - this breaks python-dotenv!")

# 2. Load it
load_dotenv(override=False)
key = os.getenv("GROQ_API_KEY", "")

# 3. Show key availability without printing key-derived details
print(f"\n[2] GROQ_API_KEY loaded: {bool(key)}")

# 4. Test against Groq API
print(f"\n[3] Testing key against Groq API...")
if not key:
    print("    [X] No key to test")
else:
    try:
        from groq import Groq
        client = Groq(api_key=key)
        models = client.models.list()
        print(f"    [OK] KEY IS VALID - {len(models.data)} models available")
        print(f"    Sample: {models.data[0].id}")
    except Exception as e:
        print(f"    [X] KEY REJECTED: {type(e).__name__}")

print("\n" + "=" * 60)
