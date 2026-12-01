import re

from app.services.nlp import extract_sections


def score_resume(text: str, skills: list[str], sections: dict[str, list[str]]) -> tuple[int, str, list[dict]]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    email_present = bool(re.search(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", text))
    phone_present = bool(re.search(r"(?:\+?\d[\d\s().-]{7,}\d)", text))
    contact_points = 10 * int(email_present) + 5 * int(phone_present)
    content_sections = ("summary", "skills", "experience", "education")
    section_count = sum(bool(sections[name]) for name in content_sections)
    section_points = round(section_count / len(content_sections) * 25)
    skill_points = min(20, len(skills) * 2)
    quantified_items = len(re.findall(r"\b\d+(?:[.,]\d+)?%?\b", "\n".join(sections["experience"])))
    impact_points = min(20, quantified_items * 5)
    word_count = len(text.split())
    if 300 <= word_count <= 900:
        length_points = 20
        length_explanation = "Resume length is within the 300–900 word target."
    elif 200 <= word_count <= 1200:
        length_points = 12
        length_explanation = "Resume length is usable; 300–900 words is the target."
    else:
        length_points = 5
        length_explanation = "Consider a concise resume between 300 and 900 words."

    breakdown = [
        {"label": "Contact details", "points": contact_points, "max_points": 15, "explanation": "10 points for an email address and 5 for a phone number."},
        {"label": "Section coverage", "points": section_points, "max_points": 25, "explanation": f"{section_count} of 4 core sections found (summary, skills, experience, education)."},
        {"label": "Technical and professional skills", "points": skill_points, "max_points": 20, "explanation": f"{len(skills)} distinct catalogued skills found; 2 points each, capped at 20."},
        {"label": "Measurable impact", "points": impact_points, "max_points": 20, "explanation": f"{quantified_items} numeric detail(s) found in experience; 5 points each, capped at 20."},
        {"label": "Resume length", "points": length_points, "max_points": 20, "explanation": length_explanation},
    ]
    score = sum(item["points"] for item in breakdown)
    label = "Strong foundation" if score >= 80 else "Good foundation" if score >= 60 else "Room to grow"
    explanation = f"Transparent score: {score}/100 from five visible checks. {section_count}/4 core sections, {len(skills)} catalogued skills, and {quantified_items} quantified experience details."
    return score, label, breakdown


def make_suggestions(text: str, skills: list[str], sections: dict[str, list[str]]) -> list[str]:
    suggestions = []
    if not re.search(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", text):
        suggestions.append("Add a professional email address near your name so recruiters can reach you.")
    if not sections["summary"]:
        suggestions.append("Add a short professional summary tailored to the roles you want.")
    if not sections["skills"]:
        suggestions.append("Create a clearly labeled skills section so relevant strengths are easy to find.")
    if not sections["experience"]:
        suggestions.append("Add a work experience section with role titles, employers, dates, and outcomes.")
    elif not re.search(r"\b\d+(?:[.,]\d+)?%?\b", "\n".join(sections["experience"])):
        suggestions.append("Add specific numbers to experience bullets to show scope and measurable outcomes.")
    if not sections["education"]:
        suggestions.append("Include your education, training, or relevant certifications.")
    if len(skills) < 5:
        suggestions.append("Make relevant tools and skills explicit in context; only list skills you can confidently discuss.")
    if len(text.split()) > 1200:
        suggestions.append("Tighten repeated details and prioritize the most relevant accomplishments.")
    if not suggestions:
        suggestions.append("Tailor the first few experience bullets to the specific job description you are targeting.")
    return suggestions[:6]
