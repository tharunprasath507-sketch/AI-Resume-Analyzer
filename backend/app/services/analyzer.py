from datetime import datetime, timezone

from app.schemas import AnalysisResponse
from app.services.nlp import extract_sections, extract_skills, section_entries
from app.services.recommender import recommend_jobs
from app.services.scoring import make_suggestions, score_resume


def analyze_resume_text(text: str, filename: str, analysis_id: int | None = None) -> AnalysisResponse:
    sections = extract_sections(text)
    skills = extract_skills(text)
    score, score_label, score_breakdown = score_resume(text, skills, sections)
    recommendations = recommend_jobs(text, skills)
    missing_skills = recommendations[0]["missing_skills"] if recommendations else []
    return AnalysisResponse(
        id=analysis_id,
        filename=filename,
        created_at=datetime.now(timezone.utc),
        score=score,
        score_label=score_label,
        score_explanation=f"{score}/100 from five transparent checks. The score is a resume-structure signal, not a measure of your worth or employability.",
        score_breakdown=score_breakdown,
        skills=skills,
        education=section_entries(sections["education"]),
        experience=section_entries(sections["experience"]),
        missing_skills=missing_skills,
        suggestions=make_suggestions(text, skills, sections),
        recommendations=recommendations,
    )
