from pydantic import BaseModel, Field
from typing import List


class ResumeAnalysisResponse(BaseModel):
    """
    Output model returned to the Spring Boot backend after resume analysis.
    """
    skills: List[str] = Field(
        default=[],
        description="List of skills detected in the resume"
    )
    score: int = Field(
        default=0,
        ge=0,
        le=100,
        description="Resume quality score out of 100"
    )
    experience_level: str = Field(
        default="junior",
        description="Detected experience level: junior | mid | senior"
    )
    missing_skills: List[str] = Field(
        default=[],
        description="Skills missing for the target job role"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "skills": ["Java", "Spring Boot", "SQL"],
                "score": 65,
                "experience_level": "mid",
                "missing_skills": ["Docker", "Microservices"]
            }
        }


class HealthCheckResponse(BaseModel):
    """
    Response model for the /health endpoint.
    """
    status: str = Field(description="Service status message")
    version: str = Field(description="Current service version")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "AI service running",
                "version": "1.0.0"
            }
        }