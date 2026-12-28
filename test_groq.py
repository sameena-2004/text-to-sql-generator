
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env
load_dotenv()

# Read API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
else:
    try:
        client = Groq(api_key=api_key)

        print("Groq client initialized successfully!")

    except Exception as e:
        print("Error:", e)
