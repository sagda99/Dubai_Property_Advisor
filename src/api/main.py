import logging, os, time
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from src.ai.aliases import normalize
from src.ai.llm import answer
from src.config import ATTRIBUTION
from src.queries import market_queries, community_queries, rental_queries, project_queries

app = FastAPI(title="Dubai Property Dashboard")
HITS: dict[str, deque] = defaultdict(deque)
CHAT_LIMIT = int(os.getenv("CHAT_LIMIT_PER_MIN", "6"))

def limited(request: Request) -> bool:
    ip = (request.headers.get("x-forwarded-for") or request.client.host or "?").split(",")[0].strip()
    now, hits = time.time(), HITS[ip]
    while hits and now - hits[0] > 60:
        hits.popleft()
    if len(hits) >= CHAT_LIMIT:
        return True
    hits.append(now)
    return False

class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=8000)

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    history: list[Turn] = []
    language: Literal["Arabic", "English"] | None = None

def guarded(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception:
        logging.exception("query failed")
        raise HTTPException(502, "Data source unavailable")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/meta")
def meta():
    return {"attribution": ATTRIBUTION}

@app.get("/api/market")
def market():
    return guarded(market_queries.get_market_history)

@app.get("/api/communities")
def communities(sort: str = "price_median", desc: bool = True, search: str = Query("", max_length=60)):
    return guarded(community_queries.list_communities, sort, desc, search)

@app.get("/api/community")
def community(name: str = Query(max_length=80)):
    return guarded(community_queries.community_series, normalize(name))

@app.get("/api/yields")
def yields(limit: int = Query(10, ge=1, le=50)):
    return guarded(rental_queries.get_top_rental_yields, limit)

@app.get("/api/projects")
def projects(project: str = "", developer: str = "", area: str = "", limit: int = Query(10, ge=1, le=50)):
    return guarded(project_queries.search_projects, project, developer, area, limit)

@app.post("/api/chat")
def chat(req: ChatRequest, request: Request):
    if limited(request):
        raise HTTPException(429, "Too many questions. Please wait a minute.")
    try:
        out = answer(req.question, [t.model_dump() for t in req.history], req.language)
    except Exception:
        logging.exception("chat failed")
        raise HTTPException(502, "Advisor unavailable")
    return {**out, "source": ATTRIBUTION}

WEB = Path(__file__).resolve().parents[2] / "web"
app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
