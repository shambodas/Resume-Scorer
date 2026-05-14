"""
Extracts skills from text by matching against the skills database.
Uses n-gram matching so multi-word skills like "machine learning" are caught.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.preprocessor import get_ngrams
from data.skills_database import TECHNICAL_SKILLS, SOFT_SKILLS, ALL_TECHNICAL_SKILLS


def extract_skills(text: str) -> dict:
    """
    Extract all recognizable skills from text.

    Returns:
    {
        "technical": { "programming_languages": [...], "ml_ai": [...], ... },
        "soft_skills": [...],
        "all_technical_flat": [...],
        "total_skills_found": int
    }
    """
    ngrams_set = set(get_ngrams(text))

    technical = {}
    all_technical_flat = []

    for category, skills in TECHNICAL_SKILLS.items():
        found = [skill for skill in skills if skill in ngrams_set]
        technical[category] = found
        all_technical_flat.extend(found)

    soft = [s for s in SOFT_SKILLS if s in ngrams_set]
    all_technical_flat = list(dict.fromkeys(all_technical_flat))  # dedupe

    return {
        "technical": technical,
        "soft_skills": soft,
        "all_technical_flat": all_technical_flat,
        "total_skills_found": len(all_technical_flat) + len(soft)
    }


def compare_skills(resume_skills: dict, jd_skills: dict) -> dict:
    """
    Compare skills between resume and JD.

    Returns:
    {
        "matched":  [...],   skills in BOTH resume and JD
        "missing":  [...],   skills in JD but NOT in resume  <- most important
        "extra":    [...],   skills in resume but not in JD
        "match_rate": float  matched / total_jd_skills
    }
    """
    resume_set = set(resume_skills["all_technical_flat"] + resume_skills["soft_skills"])
    jd_set     = set(jd_skills["all_technical_flat"]     + jd_skills["soft_skills"])

    matched = sorted(resume_set & jd_set)
    missing = sorted(jd_set - resume_set)
    extra   = sorted(resume_set - jd_set)

    match_rate = round(len(matched) / len(jd_set) * 100, 1) if jd_set else 0.0

    return {
        "matched":    matched,
        "missing":    missing,
        "extra":      extra,
        "match_rate": match_rate
    }
