"""
scorer.py — Full analysis pipeline

Orchestrates all components and returns a single complete result dict.
This is what app.py calls.
"""

from src.skill_extractor import extract_skills, compare_skills
from src.vectorizer import compute_tfidf_similarity


def generate_suggestions(missing_skills: list, similarity_percent: float) -> list:
    """
    Generate actionable improvement suggestions based on skill gaps.
    Rules are additive — multiple suggestions may fire depending on score thresholds.
    """
    suggestions = []

    if not missing_skills and similarity_percent >= 80:
        suggestions.append("Strong match — your resume aligns well with this job description.")
        return suggestions

    if similarity_percent < 40:
        suggestions.append(
            "Overall text similarity is low. Consider restructuring your resume "
            "to use the same terminology as the job description."
        )

    if similarity_percent < 60:
        suggestions.append(
            "Add more context around your experiences using keywords directly "
            "from the job description."
        )

    if missing_skills:
        top_missing = missing_skills[:5]
        suggestions.append(
            f"Top missing skills to add or highlight: {', '.join(top_missing)}."
        )

    if len(missing_skills) > 5:
        suggestions.append(
            f"You are missing {len(missing_skills)} skills mentioned in the JD. "
            f"Prioritize learning: {', '.join(missing_skills[:3])}."
        )

    if similarity_percent >= 60:
        suggestions.append(
            "Good match overall. Focus on quantifying your existing experiences "
            "with numbers and outcomes."
        )

    return suggestions


def get_match_label(score: float) -> dict:
    """Return label and color hint based on score."""
    if score >= 80:
        return {"label": "Excellent Match",  "color": "green"}
    elif score >= 60:
        return {"label": "Good Match",       "color": "yellowgreen"}
    elif score >= 40:
        return {"label": "Moderate Match",   "color": "orange"}
    elif score >= 20:
        return {"label": "Weak Match",       "color": "orangered"}
    else:
        return {"label": "Poor Match",       "color": "red"}


def analyze(resume_text: str, jd_text: str) -> dict:
    """
    Full analysis pipeline.

    1. Extract skills from both documents
    2. Compare skill sets
    3. Compute TF-IDF cosine similarity
    4. Compute weighted overall score
    5. Generate suggestions
    6. Return complete result

    Scoring weights:
    - TF-IDF cosine similarity: 60%  (overall language/content match)
    - Skill match rate:          40%  (specific skills matched)

    Overall Score = (tfidf_score * 0.6) + (skill_score * 0.4)
    """
    if not resume_text.strip() or not jd_text.strip():
        return {"error": "Both resume and job description text are required."}

    # Step 1: Extract skills
    resume_skills = extract_skills(resume_text)
    jd_skills     = extract_skills(jd_text)

    # Step 2: Compare skills
    skill_comparison = compare_skills(resume_skills, jd_skills)

    # Step 3: TF-IDF similarity
    tfidf_result = compute_tfidf_similarity(resume_text, jd_text)

    # Step 4: Weighted overall score
    # 60% weight on full-document content match, 40% weight on skill-specific match
    tfidf_score = tfidf_result["similarity_percent"]   # 0-100
    skill_score = skill_comparison["match_rate"]        # 0-100

    overall_score = round((tfidf_score * 0.6) + (skill_score * 0.4), 1)
    match_info    = get_match_label(overall_score)

    # Step 5: Find JD keywords missing from resume (for the keyword gap section)
    resume_top_terms_set = set(tfidf_result["top_resume_terms"])
    jd_keywords_missing  = [
        term for term in tfidf_result["top_jd_terms"]
        if term not in resume_top_terms_set
    ][:10]

    # Step 6: Suggestions
    suggestions = generate_suggestions(skill_comparison["missing"], overall_score)

    return {
        "overall_score":    overall_score,
        "match_label":      match_info["label"],
        "match_color":      match_info["color"],

        "tfidf_similarity": tfidf_score,
        "skill_match_rate": skill_score,

        "skills": {
            "resume_skills":  resume_skills["all_technical_flat"],
            "jd_skills":      jd_skills["all_technical_flat"],
            "matched":        skill_comparison["matched"],
            "missing":        skill_comparison["missing"],
            "extra":          skill_comparison["extra"],
            "resume_soft":    resume_skills["soft_skills"],
            "jd_soft":        jd_skills["soft_skills"],
        },

        "tfidf": {
            "top_jd_terms":                    tfidf_result["top_jd_terms"],
            "top_resume_terms":                tfidf_result["top_resume_terms"],
            "jd_keywords_missing_from_resume": jd_keywords_missing,
        },

        "suggestions": suggestions,

        "stats": {
            "resume_total_skills": resume_skills["total_skills_found"],
            "jd_total_skills":     jd_skills["total_skills_found"],
            "matched_count":       len(skill_comparison["matched"]),
            "missing_count":       len(skill_comparison["missing"]),
        }
    }
