"""
Resume Analyzer AI Microservice
================================
FastAPI application entry point.

The NLP model is loaded ONCE at startup and stored in app.state
to avoid reloading on every request (performance-critical).
"""

from contextlib import asynccontextmanager

import spacy
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.routes.resume_routes import router
from app.services.skill_extractor import SkillExtractor
from app.services.resume_analyzer import ResumeAnalyzer


# ---------------------------------------------------------------------------
# Lifespan — loads heavy models once at startup, cleans up on shutdown
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Load the spaCy NLP model once at startup.
    Attach shared service instances to app.state so routes can access them.
    """
    print(f"[STARTUP] Loading spaCy model '{settings.SPACY_MODEL}'...")
    try:
        nlp = spacy.load(settings.SPACY_MODEL)
    except OSError:
        print(
            f"[ERROR] spaCy model '{settings.SPACY_MODEL}' not found. "
            f"Run: python -m spacy download {settings.SPACY_MODEL}"
        )
        raise

    skill_extractor = SkillExtractor(nlp)
    app.state.resume_analyzer = ResumeAnalyzer(skill_extractor)

    print("[STARTUP] AI service ready.")
    yield

    # Cleanup (if needed in future)
    print("[SHUTDOWN] AI service stopped.")


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI/NLP microservice for resume analysis. "
        "Extracts skills, calculates score, detects experience level, "
        "and identifies missing skills for target job roles."
    ),
    lifespan=lifespan,
)

# CORS — allow Spring Boot backend to call this service
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to backend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(router)