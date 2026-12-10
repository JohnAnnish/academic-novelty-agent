from fastapi import FastAPI
from fastapi.responses import JSONResponse
import logging
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from agent import run_agent

app = FastAPI(title="Academic Novelty Checker API")
logger = logging.getLogger(__name__)

# Allow the React frontend (running on a different port) to communicate with this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class NoveltyRequest(BaseModel):
    abstract: str = Field(min_length=1, max_length=20000)

    @field_validator("abstract", mode="before")
    @classmethod
    def strip_abstract(cls, value):
        return value.strip() if isinstance(value, str) else value

@app.post("/analyze")
def analyze_abstract(request: NoveltyRequest):
    try:
        # Run our AI Agent using the abstract from the frontend
        report = run_agent(request.abstract)
        return {"status": "success", "report": report}
    except Exception:
        logger.warning("Novelty analysis failed")
        return JSONResponse(
            status_code=502,
            content={"status": "error", "message": "Analysis failed. Check the backend configuration or try again."},
        )

if __name__ == "__main__":
    import uvicorn
    print("Starting FastAPI Server on http://127.0.0.1:8000...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
