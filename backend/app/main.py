
from fastapi import FastAPI

app = FastAPI(
    title="FlowPilot AI API",
    description="Business Workflow Automation System",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to FlowPilot AI",
        "status": "Backend is running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
