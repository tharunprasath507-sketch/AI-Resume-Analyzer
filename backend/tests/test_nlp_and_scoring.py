from app.services.nlp import extract_sections, extract_skills
from app.services.scoring import make_suggestions, score_resume


def test_extract_skills_uses_boundaries_and_canonical_names():
    skills = extract_skills("Python, SQL, and React.js experience; learned Pythonic design.")

    assert skills == ["python", "sql", "react"]


def test_score_is_bounded_and_explains_each_component():
    text = """jordan@example.com
    Summary
    Engineer with 8 years experience
    Skills
    Python SQL React Docker
    Experience
    Improved service throughput by 35% across 4 teams.
    Education
    BS Computer Science
    """
    sections = extract_sections(text)
    score, label, breakdown = score_resume(text, extract_skills(text), sections)

    assert 0 <= score <= 100
    assert sum(item["points"] for item in breakdown) == score
    assert len(breakdown) == 5
    assert label


def test_suggestions_do_not_claim_missing_sections_when_present():
    text = """jordan@example.com
    Summary
    Experienced engineer
    Skills
    Python SQL React
    Experience
    Built products for 3 teams
    Education
    BS Computer Science
    """
    sections = extract_sections(text)
    suggestions = make_suggestions(text, extract_skills(text), sections)

    assert not any("Add a professional summary" in suggestion for suggestion in suggestions)
    assert not any("Add a work experience section" in suggestion for suggestion in suggestions)
