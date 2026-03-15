from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    APP_NAME: str = "Resume Analyzer AI Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # NLP Model
    SPACY_MODEL: str = "en_core_web_sm"

    # Scoring weights
    POINTS_PER_SKILL: int = 10
    POINTS_FOR_PROJECTS: int = 15
    POINTS_FOR_CERTIFICATIONS: int = 15
    POINTS_FOR_EDUCATION: int = 10
    MAX_SCORE: int = 100

    # Paths
    SKILLS_DB_PATH: str = os.path.join(
        os.path.dirname(__file__), "..", "data", "skills_database.json"
    )

    class Config:
        env_file = ".env"


settings = Settings()