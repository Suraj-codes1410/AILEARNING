from fastapi import APIRouter, HTTPException, Request, status

from app.models.request_models import ResumeAnalysisRequest
from app.models.response_models import ResumeAnalysisResponse, HealthCheckResponse
from app.config.settings import settings

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Verify that the AI service is up and running. Used by the Spring Boot backend.",
    tags=["Health"],
)
async def health_check():
    return HealthCheckResponse(
        status="AI service running",
        version=settings.APP_VERSION,
    )


@router.post(
    "/analyze-resume",
    response_model=ResumeAnalysisResponse,
    summary="Analyze Resume",
    description=(
        "Accepts raw resume text and an optional target job role. "
        "Returns detected skills, resume score (0–100), experience level, "
        "and missing skills for the target role."
    ),
    tags=["Resume Analysis"],
    responses={
        400: {"description": "Invalid or empty resume text"},
        500: {"description": "Internal AI processing error"},
    },
)
async def analyze_resume(
    payload: ResumeAnalysisRequest,
    request: Request,
):
    """
    Full 5-step resume analysis pipeline:
      1. Text cleaning
      2. Skill extraction (keyword + NLP)
      3. Experience level detection
      4. Resume scoring
      5. Missing skill detection
    """
    try:
        analyzer = request.app.state.resume_analyzer
        result = analyzer.analyze(
            resume_text=payload.resume_text,
            target_job_role=payload.target_job_role,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI processing error: {str(e)}",
        )