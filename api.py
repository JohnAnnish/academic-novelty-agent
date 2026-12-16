from fastapi import FastAPI
from fastapi.responses import JSONResponse
import logging
import os
from typing import Literal
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from agent import run_agent

app = FastAPI(title="Academic Novelty Checker API")
logger = logging.getLogger(__name__)

# Restrict browser access to explicitly configured frontend origins.
origins = [
    origin.strip() for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    ).split(",") if origin.strip() and origin.strip() != "*"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
def health():
    """Liveness only; does not call external providers."""
    return {"status": "ok"}


class NoveltyRequest(BaseModel):
    abstract: str = Field(min_length=1, max_length=20000)

    @field_validator("abstract", mode="before")
    @classmethod
    def strip_abstract(cls, value):
        return value.strip() if isinstance(value, str) else value

class NoveltyResponse(BaseModel):
    status: Literal["success"] = "success"
    report: str


def normalize_report(content):
    """Return only readable final-report text, not internal provider blocks."""
    if isinstance(content, str):
        report = content.strip()
    elif isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                text = block
            elif isinstance(block, dict) and block.get("type", "text") == "text":
                text = block.get("text")
            else:
                continue
            if isinstance(text, str) and text.strip():
                parts.append(text.strip())
        report = "\n\n".join(parts)
    else:
        report = ""
    if not report:
        raise ValueError("No readable report")
    return report


@app.post("/analyze", response_model=NoveltyResponse)
def analyze_abstract(request: NoveltyRequest):
    try:
        # Run our AI Agent using the abstract from the frontend
        report = normalize_report(run_agent(request.abstract))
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
