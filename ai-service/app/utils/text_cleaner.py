import re
import string


def clean_text(text: str) -> str:
    """
    Clean and normalize resume text before NLP processing.

    Steps:
        1. Strip leading/trailing whitespace
        2. Convert to lowercase
        3. Remove special characters (keep letters, numbers, spaces)
        4. Collapse multiple spaces into one
    """
    if not text:
        return ""

    # Strip whitespace
    text = text.strip()

    # Lowercase
    text = text.lower()

    # Remove punctuation except hyphens (useful for terms like "full-stack")
    text = re.sub(r"[^\w\s\-]", " ", text)

    # Replace multiple whitespace / newlines with a single space
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_sentences(text: str) -> list[str]:
    """
    Split text into sentences using simple heuristics.
    Used for keyword-level analysis.
    """
    # Split on common sentence delimiters
    sentences = re.split(r"[.!?\n;]", text)
    return [s.strip() for s in sentences if s.strip()]


def normalize_skill(skill: str) -> str:
    """
    Normalize a skill string for consistent comparison.
    """
    return skill.strip().lower()