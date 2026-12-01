import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import get_settings
from app.core.database import init_db
from app.core.logging import setup_logging

log = logging.getLogger(__name__)
DISCLAIMER = ("ComplaintLens AI supports human decision-making. Root causes are hypotheses, not findings; "
              "no automated action is taken against complainants or officers. Demo data is synthetic.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    init_db()
    yield


s = get_settings()
app = FastAPI(title=s.app_name, version="1.0.0", description=DISCLAIMER, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=s.cors_list, allow_methods=["*"], allow_headers=["*"])
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def health():
    from app.services.analytics_service import STATE
    return {"status": "ok", "app": s.app_name, "llm_configured": bool(s.gemini_api_key),
            "embedding_backend": STATE.embedder.backend if STATE.embedder else "not loaded yet",
            "disclaimer": DISCLAIMER}


@app.get("/", tags=["health"])
def api_root():
    return {"message": f"{s.app_name} API is running", "docs": "/docs", "health": "/health"}


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    log.exception("Unhandled error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
