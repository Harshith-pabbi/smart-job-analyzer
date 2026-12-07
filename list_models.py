import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

print("\nFetching available models from Groq...\n")
try:
    models = [m.id for m in client.models.list().data]
    print("Here are the models your API key has access to:")
    for m in models:
        print(f"- {m}")
except Exception as e:
    print(f"Error fetching models: {e}")
