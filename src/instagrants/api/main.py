"""FastAPI main application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from instagrants.config import get_settings

settings = get_settings()

app = FastAPI(
    title="InstaGrants API",
    description="AI-powered grant writing platform API using Dewlyn methodology",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3002",
        settings.next_public_app_url,
        "https://instagrants-production-0fa5.up.railway.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "app": "InstaGrants API", "version": "0.1.0"}


@app.get("/health")
async def health():
    """Health check for Railway/monitoring."""
    return {"status": "healthy"}


@app.get("/api/config")
async def get_config():
    """Get public app configuration."""
    return {
        "app_name": settings.next_public_app_name,
        "llm_model": settings.llm_model,
        "embedding_model": settings.embedding_model,
    }


# Import and include routers
from instagrants.api.routes import organizations, grants, proposals, ai, auth, documents, subscriptions

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(organizations.router, prefix="/api/organizations", tags=["Organizations"])
app.include_router(grants.router, prefix="/api/grants", tags=["Grants"])
app.include_router(proposals.router, prefix="/api/proposals", tags=["Proposals"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(subscriptions.router, prefix="/api/subscriptions", tags=["Subscriptions"])

# Version 0.1.0 - Added RBAC and Document Storage
