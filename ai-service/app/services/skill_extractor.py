import json
import os
import spacy
from typing import List

from app.utils.text_cleaner import clean_text, normalize_skill
from app.config.settings import settings


class SkillExtractor:
    """
    Extracts skills from resume text using two complementary methods:
      1. Keyword matching against a curated skills database (JSON)
      2. NLP Named Entity Recognition via spaCy (catches unseen skills)
    """

    def __init__(self, nlp: spacy.language.Language):
        self.nlp = nlp
        self.skills_db = self._load_skills_database()
        # Flat set of all known skills (lowercase) for fast lookup
        self._all_skills: set[str] = {
            normalize_skill(skill)
            for category_skills in self.skills_db.values()
            for skill in category_skills
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_skills_database(self) -> dict:
        db_path = os.path.normpath(settings.SKILLS_DB_PATH)
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            # Graceful fallback — service still runs without the DB
            print(f"[WARNING] skills_database.json not found at {db_path}")
            return {}

    def _keyword_match(self, cleaned_text: str) -> List[str]:
        """Match skills from the database against the cleaned resume text."""
        found: list[str] = []
        for skill in self._all_skills:
            # Use word-boundary matching to avoid partial matches
            import re
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, cleaned_text):
                found.append(skill)
        return found

    def _nlp_extract(self, raw_text: str) -> List[str]:
        """
        Use spaCy to extract NOUN chunks and named entities that could be
        technical skills not present in the database.
        """
        doc = self.nlp(raw_text[:5000])  # cap input to avoid slow processing
        candidates: list[str] = []

        # Named entities — ORG, PRODUCT often map to technologies
        for ent in doc.ents:
            if ent.label_ in ("ORG", "PRODUCT", "WORK_OF_ART"):
                candidates.append(ent.text.lower())

        # Noun chunks — captures "machine learning", "data analysis", etc.
        for chunk in doc.noun_chunks:
            text = chunk.text.lower().strip()
            if 2 <= len(text.split()) <= 3:  # 2–3 word technical phrases
                candidates.append(text)

        return candidates

    @staticmethod
    def _display_name(skill: str) -> str:
        """Convert lowercase skill key to a display-friendly title."""
        special_cases = {
            "sql": "SQL",
            "css": "CSS",
            "html": "HTML",
            "aws": "AWS",
            "gcp": "GCP",
            "ci/cd": "CI/CD",
            "rest api": "REST API",
            "oop": "OOP",
            "elk stack": "ELK Stack",
        }
        if skill in special_cases:
            return special_cases[skill]
        return skill.title()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def extract(self, resume_text: str) -> List[str]:
        """
        Primary entry point.
        Returns a deduplicated list of detected skills (display-formatted).
        """
        cleaned = clean_text(resume_text)

        # Method 1 — keyword matching
        keyword_skills = set(self._keyword_match(cleaned))

        # Method 2 — NLP extraction (only retain if also in our DB)
        nlp_candidates = set(self._nlp_extract(resume_text))
        nlp_confirmed = nlp_candidates & self._all_skills

        # Merge both sets
        all_skills = keyword_skills | nlp_confirmed

        return sorted([self._display_name(s) for s in all_skills])

    def get_required_skills_for_role(self, role: str) -> List[str]:
        """
        Returns required skills for a well-known job role.
        Extend this mapping as needed.
        """
        role_lower = role.lower()
        role_map: dict[str, List[str]] = {
            "backend developer": ["java", "spring boot", "sql", "docker", "microservices", "rest api", "git"],
            "frontend developer": ["react", "javascript", "css", "html", "typescript", "git"],
            "fullstack developer": ["react", "javascript", "css", "html", "java", "spring boot", "sql", "git", "docker"],
            "data scientist": ["python", "machine learning", "pandas", "numpy", "sql", "scikit-learn"],
            "devops engineer": ["docker", "kubernetes", "ci/cd", "aws", "linux", "bash", "terraform"],
            "mobile developer": ["android", "kotlin", "java", "flutter", "rest api", "git"],
        }

        for key, skills in role_map.items():
            if key in role_lower or role_lower in key:
                return skills

        # Fallback — return general skills
        return self.skills_db.get("general", [])