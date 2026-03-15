import re
from typing import List, Tuple

from app.services.skill_extractor import SkillExtractor
from app.utils.text_cleaner import clean_text, normalize_skill
from app.config.settings import settings
from app.models.response_models import ResumeAnalysisResponse


class ResumeAnalyzer:
    """
    Orchestrates the full resume analysis pipeline:
      Step 1 — Text Cleaning
      Step 2 — Skill Extraction
      Step 3 — Experience Level Detection
      Step 4 — Resume Scoring
      Step 5 — Missing Skill Detection
    """

    # ---------------------------------------------------------------
    # Experience level keyword rules
    # ---------------------------------------------------------------
    JUNIOR_KEYWORDS = [
        "intern", "internship", "student", "graduate", "fresher",
        "entry level", "entry-level", "trainee", "beginner", "0-1 year", "1 year"
    ]
    MID_KEYWORDS = [
        "developer", "engineer", "programmer", "analyst", "associate",
        "2 years", "3 years", "4 years", "mid level", "mid-level"
    ]
    SENIOR_KEYWORDS = [
        "senior", "lead", "principal", "architect", "manager", "director",
        "head of", "staff engineer", "5 years", "6 years", "7 years",
        "8 years", "9 years", "10 years", "10+ years"
    ]

    # ---------------------------------------------------------------
    # Scoring keyword buckets
    # ---------------------------------------------------------------
    EDUCATION_KEYWORDS = [
        "bachelor", "master", "phd", "b.tech", "m.tech", "b.e", "m.e",
        "degree", "university", "college", "computer science", "engineering"
    ]
    PROJECT_KEYWORDS = [
        "project", "built", "developed", "created", "implemented",
        "designed", "deployed", "architected", "launched"
    ]
    CERTIFICATION_KEYWORDS = [
        "certified", "certification", "aws certified", "google certified",
        "microsoft certified", "oracle", "coursera", "udemy", "certificate"
    ]

    def __init__(self, skill_extractor: SkillExtractor):
        self.skill_extractor = skill_extractor

    # ---------------------------------------------------------------
    # Step 3 — Experience level detection
    # ---------------------------------------------------------------

    def _detect_experience_level(self, text: str) -> str:
        """
        Returns 'junior' | 'mid' | 'senior' based on keyword analysis.
        Priority: senior > mid > junior (more specific wins).
        """
        cleaned = clean_text(text)

        def _matches(keywords: List[str]) -> int:
            return sum(1 for kw in keywords if re.search(r"\b" + re.escape(kw) + r"\b", cleaned))

        senior_score = _matches(self.SENIOR_KEYWORDS)
        mid_score = _matches(self.MID_KEYWORDS)
        junior_score = _matches(self.JUNIOR_KEYWORDS)

        if senior_score > 0:
            return "senior"
        if mid_score > 0:
            return "mid"
        return "junior"

    # ---------------------------------------------------------------
    # Step 4 — Resume scoring
    # ---------------------------------------------------------------

    def _calculate_score(self, skills: List[str], text: str) -> int:
        """
        Score calculation:
          +10 per detected skill (capped at 5 skills worth = 50 pts)
          +15 if projects mentioned
          +15 if certifications mentioned
          +10 if education mentioned
          +10 if senior experience level
        """
        cleaned = clean_text(text)
        score = 0

        # Skills (max contribution: 50 points)
        skill_points = min(len(skills) * settings.POINTS_PER_SKILL, 50)
        score += skill_points

        # Projects
        if any(kw in cleaned for kw in self.PROJECT_KEYWORDS):
            score += settings.POINTS_FOR_PROJECTS

        # Certifications
        if any(kw in cleaned for kw in self.CERTIFICATION_KEYWORDS):
            score += settings.POINTS_FOR_CERTIFICATIONS

        # Education
        if any(kw in cleaned for kw in self.EDUCATION_KEYWORDS):
            score += settings.POINTS_FOR_EDUCATION

        return min(score, settings.MAX_SCORE)

    # ---------------------------------------------------------------
    # Step 5 — Missing skill detection
    # ---------------------------------------------------------------

    def _find_missing_skills(
        self,
        detected_skills: List[str],
        target_role: str
    ) -> List[str]:
        """
        Compares detected skills against required skills for the target role.
        Returns skills that are required but not found in the resume.
        """
        required = self.skill_extractor.get_required_skills_for_role(target_role)
        detected_lower = {normalize_skill(s) for s in detected_skills}

        missing = [
            s.title() if s not in ("sql", "css", "html", "aws", "rest api") else s.upper()
            for s in required
            if normalize_skill(s) not in detected_lower
        ]
        return missing

    # ---------------------------------------------------------------
    # Main pipeline
    # ---------------------------------------------------------------

    def analyze(self, resume_text: str, target_job_role: str | None = None) -> ResumeAnalysisResponse:
        """
        Run the full 5-step resume analysis pipeline.
        """
        # Step 1 — Text cleaning happens inside each sub-component
        # Step 2 — Skill extraction
        skills = self.skill_extractor.extract(resume_text)

        # Step 3 — Experience level detection
        experience_level = self._detect_experience_level(resume_text)

        # Step 4 — Scoring
        score = self._calculate_score(skills, resume_text)

        # Step 5 — Missing skills (only if target role provided)
        missing_skills: List[str] = []
        if target_job_role:
            missing_skills = self._find_missing_skills(skills, target_job_role)

        return ResumeAnalysisResponse(
            skills=skills,
            score=score,
            experience_level=experience_level,
            missing_skills=missing_skills,
        )