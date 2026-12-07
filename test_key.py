from groq import Groq
key = input("Paste your NEW key here and press Enter: ").strip()
print("Testing key...")
try:
    Groq(api_key=key).models.list()
    print("\n✅ SUCCESS! The key is valid.")
    with open(".env", "w") as f:
        f.write(f"GROQ_API_KEY={key}\n")
    print("✅ Saved to .env file.")
except Exception as e:
    print(f"\n❌ FAILED: {type(e).__name__}")
