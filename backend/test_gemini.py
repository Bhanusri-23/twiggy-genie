
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: Gemini API key not found in .env")
else:
    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents="Hello Gemini! Introduce yourself in one sentence."
        )

        print("GEMINI CONNECTION SUCCESSFUL!")
        print("\nGemini Response:")
        print(response.text)

    except Exception as e:
        print("Gemini Connection Error:")
        print(e)
