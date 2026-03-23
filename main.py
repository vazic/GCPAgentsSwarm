from fastapi import FastAPI
from pydantic import BaseModel
import os
from google import genai

client = genai.Client(vertexai=True, location="us-central1")
model_id = "gemini-2.5-pro"

app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/generate")
def generate(request: PromptRequest):
    response = client.models.generate_content(
        model=model_id,
        contents=request.prompt
    )
    return {"draft": response.text, "status": "SUCCESS"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
