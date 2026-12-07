import os
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

print("Fetching available models from Groq...")
try:
    models = [m.id for m in client.models.list().data]
except Exception as e:
    print(f"Error fetching models: {e}")
    exit(1)

print("\nAvailable models on your account:")
for m in models:
    print(f"- {m}")

# Try to find a good text model
preferred = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "llama3-70b-8192", "gemma2-9b-it"]
chosen = None
for p in preferred:
    if p in models:
        chosen = p
        break

if not chosen and models:
    chosen = models[0]

if chosen:
    print(f"\n✅ Automatically selecting: {chosen}")
    # Update analyzer.py
    with open("analyzer.py", "r", encoding="utf-8") as f:
        code = f.read()

    code = re.sub(r'MODEL\s*=\s*".*?"', f'MODEL = "{chosen}"', code)

    with open("analyzer.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("✅ analyzer.py has been updated with this model!")
    print("\nNow restart Streamlit to apply the changes.")
else:
    print("❌ No models found. Check your Groq account.")
