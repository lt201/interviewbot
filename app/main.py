from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import health, interview

app = FastAPI(title="InterviewBot", version="0.1.0")

app.include_router(health.router)
app.include_router(interview.router)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/ui", StaticFiles(directory=str(STATIC_DIR), html=True), name="ui")


@app.get("/")
async def root():
    return {"service": "InterviewBot", "docs": "/docs", "ui": "/ui"}
