
from backend.model_fallback import get_model_response

prompt = """
Explain the role of an enterprise IT support agent
in two simple sentences.
"""

try:
    print("\nTesting the model fallback system...")

    response = get_model_response(prompt)

    print("\nFinal AI Response:")
    print(response)

except Exception as error:
    print("\nFallback test failed:")
    print(type(error).__name__, error)
