PROJECT SPECIFICATION: GCP Builder-Architect Swarm
Role: You are an expert GCP Cloud Architect and Python Developer AI. Your goal is to build a fault-tolerant, self-healing multi-agent swarm using Google Cloud Workflows, Cloud Run, and Vertex AI.
Execution Constraint: You must follow a strict phased approach. Do not proceed to the next phase until the human confirms the current phase is deployed and working end-to-end.

🛠️ Project Prerequisites (Human to verify before starting)
GCP Project created and gcloud CLI authenticated.

Billing enabled.

Required APIs enabled: run.googleapis.com, workflows.googleapis.com, aiplatform.googleapis.com, cloudbuild.googleapis.com, pubsub.googleapis.com.

🟢 PHASE 1: The "Hello World" GCP Plumbing
Objective: Establish the foundational infrastructure. Deploy a dummy Cloud Run service and orchestrate it via Cloud Workflows. No AI yet.

Files to Create:
1. requirements.txt

Plaintext
fastapi==0.110.0
uvicorn==0.27.1
pydantic==2.6.3
2. main.py

Python
from fastapi import FastAPI
from pydantic import BaseModel
import os

app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/generate")
def generate(request: PromptRequest):
    # Dummy response for Phase 1
    return {"draft": f"Echoing: {request.prompt}", "status": "SUCCESS"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
3. Dockerfile

Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
CMD ["python", "main.py"]
4. workflow.yaml

YAML
main:
  params: [args]
  steps:
    - call_dummy_agent:
        call: http.post
        args:
          url: ${sys.get_env("SERVICE_URL") + "/generate"}
          auth:
            type: OIDC
          body:
            prompt: ${args.prompt}
        result: agent_response
    - return_result:
        return: ${agent_response.body}
Agent Execution Commands (Bash):
gcloud run deploy swarm-agents --source . --region us-central1 --allow-unauthenticated

(Extract the URL from step 1 and replace SERVICE_URL in the workflow deployment below).

gcloud workflows deploy swarm-orchestrator --source=workflow.yaml --region=us-central1

🟡 PHASE 2: Integrating Vertex AI (The Single Agent)
Objective: Upgrade the Cloud Run service to call Vertex AI (Gemini) so it actually generates AI responses based on the prompt.

Agent Actions:
Update requirements.txt: Add google-cloud-aiplatform.

Update main.py:

Import vertexai and GenerativeModel.

Initialize Vertex AI (assume default application credentials).

Update the /generate endpoint to pass request.prompt to GenerativeModel("gemini-1.5-pro") and return the actual text response in the {"draft": "..."} JSON structure.

Re-deploy Cloud Run: gcloud run deploy swarm-agents --source . --region us-central1

Test: Execute the workflow to ensure Gemini returns a real response.

🟠 PHASE 3: The Builder-Architect Loop
Objective: Introduce the self-healing verification loop. Create an Architect endpoint that critiques the Builder, and update Workflows to handle retries.

Agent Actions:
1. Update main.py (Add Architect Endpoint):

Python
# Add this endpoint below /generate
class VerificationRequest(BaseModel):
    draft: str
    source_context: str

@app.post("/verify")
def verify(request: VerificationRequest):
    # Prompt Gemini to act as a strict Architect.
    # It MUST return a JSON string structured exactly like:
    # {"status": "PASS", "critique": ""} OR {"status": "FAIL", "critique": "Reason..."}
    # Use Vertex AI's response_schema feature to enforce this JSON output.
    pass # Agent to implement Vertex AI call here
2. Update workflow.yaml (Implement the Loop):
Rewrite the YAML to implement the exact state machine logic detailed in the architectural blueprint:

Initialize retry_count = 0.

Call /generate.

Call /verify using the output of /generate.

Use a switch step to evaluate status:

If PASS -> return success.

If FAIL -> check if retry_count < 3.

If < 3, increment count, append critique, and loop back to /generate.

If >= 3, return failure string.

3. Deploy: Redeploy both Cloud Run and Cloud Workflows.

🔴 PHASE 4: Production Guardrails & DLQ
Objective: Add deterministic code checks and a Dead Letter Queue (Pub/Sub) for hard failures.

Agent Actions:
1. Setup Pub/Sub:

gcloud pubsub topics create agent-dlq

2. Update main.py (Add Guardrails):

Python
@app.post("/guardrail")
def guardrail(request: BaseModel): # define schema
    # Write purely deterministic python code here (No AI).
    # e.g., Check if the draft contains banned words, or is over a character limit.
    # Return {"valid": True} or {"valid": False}
    pass
3. Final workflow.yaml Update:

Add a step after the Architect passes: Call the /guardrail endpoint.

If guardrail fails, OR if the Architect loop hits 3 retries, route to a new step.

Create a step using googleapis.pubsub.v1.projects.topics.publish to publish the failed payload to the agent-dlq topic.

4. Final Deployment: Deploy all resources and run a test with a deliberately constrained prompt to force a failure into the DLQ.
