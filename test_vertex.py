from google import genai
from google.genai import errors

# Initialize the new standard unified client with Vertex AI routing enabled
client = genai.Client(
    vertexai=True,
    project="my-ai-test-448504", 
    location="us-central1"
)

models_to_test = [
    "gemini-2.5-pro" # Replaced deprecated 3-pro-preview
]

for m in models_to_test:
    try:
        response = client.models.generate_content(
            model=m,
            contents="hello"
        )
        print(f"SUCCESS: {m}")
    except errors.APIError as e:
        print(f"FAILED: {m} - API Error: {e.message}")
    except Exception as e:
        print(f"FAILED: {m} - {type(e).__name__}")