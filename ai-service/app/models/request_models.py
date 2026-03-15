from pydantic import BaseModel, Field, validator
from typing import Optional


class ResumeAnalysisRequest(BaseModel):
    """
    Input model for resume analysis.
    Sent by the Spring Boot backend.
    """
    resume_text: str = Field(
        ...,
        min_length=10,
        description="Raw resume text to be analyzed"
    )
    target_job_role: Optional[str] = Field(
        default=None,
        description="Target job role for missing skill detection (e.g. 'Backend Developer')"
    )

    @validator("resume_text")
    def resume_text_must_not_be_blank(cls, v):
        if not v or not v.strip():
            raise ValueError("Resume text cannot be empty")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "resume_text": "Java developer with 3 years of Spring Boot and SQL experience. Built REST APIs and microservices.",
                "target_job_role": "Backend Developer"
            }
        }