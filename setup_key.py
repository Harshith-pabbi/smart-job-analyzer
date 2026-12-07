import os
from groq import Groq

print("\n--- GROQ API KEY SETUP ---")
print("1. Go to https://console.groq.com/keys")
print("2. Click 'Create API Key'")
print("3. Copy the FULL key (it starts with gsk_ and is 56 characters long)\n")

key = input("Paste your API key here and press Enter: ").strip()

if not key:
    print("No key entered. Exiting.")
    exit(1)

print("\nTesting the supplied key...")
try:
    client = Groq(api_key=key)
    models = client.models.list()
    print(f"✅ SUCCESS! Key is valid. Found {len(models.data)} models available.")
    
    # Save to .env
    with open(".env", "w", encoding="ascii") as f:
        f.write(f"GROQ_API_KEY={key}\n")
    print("✅ Key successfully saved to .env file.")
    print("\nNow restart Streamlit to apply the changes:")
    print("Press Ctrl+C in your Streamlit terminal, then run: python -m streamlit run app.py")
    
except Exception as e:
    print(f"\n❌ FAILED: The key was rejected by Groq.")
    print(f"Error type: {type(e).__name__}")
    print("\nMake sure you copied the FULL key from the Groq console, not the masked version.")
