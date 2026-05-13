# server/http_server.py
# FastAPI HTTP server — entry point for the voice assistant.
# Exposes a single POST /query endpoint that runs the full pipeline.
#
# Run with:
#   uvicorn server.http_server:app --reload --port 8000

from fastapi import FastAPI
from pydantic import BaseModel
from core.orchestrator import handle


app = FastAPI(title="Car Voice Assistant")


class QueryRequest(BaseModel):
    query: str
    session_id: str = "default"


class QueryResponse(BaseModel):
    session_id: str
    query: str
    message: object


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    result = handle(req.query, req.session_id)
    return QueryResponse(
        session_id=req.session_id,
        query=req.query,
        message=result["message"]
    )