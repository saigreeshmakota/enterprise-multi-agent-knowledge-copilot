
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Get Groq API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

# Initialize Groq client
client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-20b"

try:
    print("Connecting to Groq...")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": "Explain what an enterprise AI support agent does in two sentences."
            }
        ]
    )

    print("\nGroq connection successful!")
    print("Model:", MODEL_NAME)
    print("Response:", response.choices[0].message.content)

except Exception as error:
    print("\nGroq request failed:")
    print(type(error).__name__, error)
