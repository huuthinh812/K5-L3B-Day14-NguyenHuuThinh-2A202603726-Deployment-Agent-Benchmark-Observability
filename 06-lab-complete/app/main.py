import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from time import perf_counter

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from redis.exceptions import RedisError

from app.auth import verify_api_key
from app.config import settings
from app.cost_guard import check_budget, record_cost
from app.rate_limiter import check_rate_limit
from app.redis_client import r, redis_healthy
from utils.mock_llm import MOCK_RESPONSES, ask as llm_ask


logger = logging.getLogger("agent")
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())
logger.propagate = False

# Match the lab's word-based token estimate for any answer the mock can return.
MAX_OUTPUT_TOKENS = max(
    len(answer.split()) * 2
    for responses in MOCK_RESPONSES.values()
    for answer in responses
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        yield
    finally:
        # Uvicorn drains in-flight requests before shutting down the lifespan.
        r.close()


app = FastAPI(title="Production AI Agent", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.middleware("http")
async def log_request(request: Request, call_next):
    started = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        logger.info(json.dumps({
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": "request",
            "environment": settings.environment,
            "method": request.method,
            "path": getattr(route, "path", "unmatched"),
            "status": status,
            "ms": round((perf_counter() - started) * 1000, 2),
        }))


@app.exception_handler(RedisError)
async def redis_unavailable(_request: Request, _error: RedisError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "Redis unavailable"})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    if not redis_healthy():
        raise HTTPException(status_code=503, detail="Redis unavailable")
    return {"status": "ready"}


@app.post("/ask")
def ask(body: AskRequest, api_key: str = Depends(verify_api_key)):
    check_rate_limit(api_key)
    input_tokens = len(body.question.split()) * 2
    reservation = check_budget(input_tokens, MAX_OUTPUT_TOKENS)
    try:
        answer = llm_ask(body.question)
    except Exception:
        record_cost(reservation, input_tokens=0, output_tokens=0)
        raise
    record_cost(reservation, input_tokens, len(answer.split()) * 2)
    return {"question": body.question, "answer": answer}
