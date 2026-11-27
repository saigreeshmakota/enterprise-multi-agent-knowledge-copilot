
import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama

# --------------------------------------------------
# 1. Load environment variables
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# 2. Initialize Gemini (Primary Model)
# --------------------------------------------------

gemini_llm = None

if  os.getenv("GOOGLE_API_KEY"):
    gemini_llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        max_retries=0,
        timeout=30
    )


# --------------------------------------------------
# 3. Initialize Groq (Secondary Model)
# --------------------------------------------------

groq_llm = None

if  os.getenv("GROQ_API_KEY"):
    groq_llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0
    )

# --------------------------------------------------
# 4. Initialize Ollama (Local Fallback Model)
# --------------------------------------------------

ollama_llm = ChatOllama(
    model="gemma3:4b",
    temperature=0
)


# --------------------------------------------------
# 5. Extract readable text from model responses
# --------------------------------------------------

def extract_text(content):

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, dict) and isinstance(block.get("text"), str):
                text_parts.append(block["text"])

        return "\n".join(text_parts).strip()

    return str(content).strip()


# --------------------------------------------------
# 6. Model Fallback Function
# --------------------------------------------------

def get_model_response(prompt: str) -> str:
    """
    Model execution order:

    1. Gemini
    2. Groq
    3. Ollama

    If one model fails, the next model is attempted.
    """

    providers = [
        ("Gemini", gemini_llm),
        ("Groq", groq_llm),
        ("Ollama", ollama_llm)
    ]

    errors = []

    for provider_name, model in providers:

        if model is None:

            print(f"{provider_name} skipped: API key not configured.")
            continue

        try:

            print(f"\nTrying {provider_name}...")

            response = model.invoke(prompt)

            answer = extract_text(response.content)

            if not answer:
                raise ValueError("Model returned an empty response.")

            print(f"{provider_name} responded successfully.")

            return answer

        except Exception as error:

            print(f"{provider_name} failed: {error}")

            errors.append(
                f"{provider_name}: {type(error).__name__}"
            )

    raise RuntimeError(
        "All AI providers failed. " + "; ".join(errors)
    )
