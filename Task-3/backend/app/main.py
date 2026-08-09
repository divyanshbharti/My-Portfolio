"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth_router, documents_router
from app.core.config import settings
from app.websocket.routes import router as websocket_router

app = FastAPI(title="CollabSpace API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(websocket_router)


@app.get("/api/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Minimal liveness response for local and container checks."""
    return {"status": "ok"}
