import re
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)


SKILL_ALIASES = {
    "python": ("python",),
    "java": ("java",),
    "javascript": ("javascript", "js"),
    "typescript": ("typescript", "ts"),
    "c++": ("c++",),
    "c#": ("c#", "c sharp"),
    "go": ("golang",),
    "rust": ("rust",),
    "sql": ("sql",),
    "html": ("html",),
    "css": ("css",),
    "react": ("react", "react.js", "reactjs"),
    "angular": ("angular",),
    "vue": ("vue", "vue.js", "vuejs"),
    "node.js": ("node.js", "nodejs", "node"),
    "fastapi": ("fastapi",),
    "django": ("django",),
    "flask": ("flask",),
    "spring": ("spring boot", "spring framework"),
    "rest api": ("rest api", "restful api",),
    "graphql": ("graphql",),
    "microservices": ("microservices", "microservice architecture"),
    "machine learning": ("machine learning", "ml"),
    "deep learning": ("deep learning",),
    "natural language processing": ("natural language processing", "nlp"),
    "scikit-learn": ("scikit-learn", "sklearn"),
    "pytorch": ("pytorch", "torch"),
    "tensorflow": ("tensorflow",),
    "pandas": ("pandas",),
    "numpy": ("numpy",),
    "data analysis": ("data analysis", "data analytics"),
    "data visualization": ("data visualization", "data viz"),
    "statistics": ("statistics", "statistical analysis"),
    "power bi": ("power bi",),
    "tableau": ("tableau",),
    "excel": ("excel", "microsoft excel"),
    "aws": ("aws", "amazon web services"),
    "azure": ("azure", "microsoft azure"),
    "google cloud": ("google cloud", "gcp"),
    "docker": ("docker",),
    "kubernetes": ("kubernetes", "k8s"),
    "terraform": ("terraform",),
    "ci/cd": ("ci/cd", "continuous integration", "continuous delivery"),
    "linux": ("linux",),
    "git": ("git", "github", "gitlab"),
    "postgresql": ("postgresql", "postgres"),
    "mysql": ("mysql",),
    "mongodb": ("mongodb", "mongo"),
    "redis": ("redis",),
    "sqlite": ("sqlite",),
    "communication": ("communication", "written communication", "verbal communication"),
    "leadership": ("leadership", "team leadership"),
    "project management": ("project management",),
    "agile": ("agile", "scrum"),
    "problem solving": ("problem solving", "problem-solving"),
    "customer service": ("customer service", "client support"),
    "sales": ("sales", "business development"),
    "marketing": ("marketing", "digital marketing"),
}

try:
    import spacy

    _nlp = spacy.blank("en")
    _nlp.add_pipe("sentencizer")
except (ImportError, OSError) as error:
    _nlp = None
    logger.warning("spaCy tokenizer could not be loaded; exact skill matching will use the resume text directly: %s", error)


@lru_cache(maxsize=1)
def _compiled_skill_patterns() -> list[tuple[str, re.Pattern[str]]]:
    patterns = []
    for skill, aliases in SKILL_ALIASES.items():
        alternatives = sorted((re.escape(alias) for alias in aliases), key=len, reverse=True)
        patterns.append((skill, re.compile(r"(?<![\w.])(?:" + "|".join(alternatives) + r")(?!\w)", re.IGNORECASE)))
    return patterns


def extract_skills(text: str) -> list[str]:
    bounded_text = text[:200_000]
    normalized_text = " ".join(sentence.text for sentence in _nlp(bounded_text).sents) if _nlp else bounded_text
    return [skill for skill, pattern in _compiled_skill_patterns() if pattern.search(normalized_text)]


SECTION_ALIASES = {
    "summary": ("summary", "profile", "objective", "about me", "professional summary"),
    "skills": ("skills", "technical skills", "core competencies", "key skills", "technologies"),
    "experience": ("experience", "work experience", "employment history", "professional experience", "work history"),
    "education": ("education", "academic background", "qualifications", "certifications"),
}
_HEADING_LOOKUP = {alias: key for key, aliases in SECTION_ALIASES.items() for alias in aliases}


def extract_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {name: [] for name in SECTION_ALIASES}
    current: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        heading = re.sub(r"[:\s]+$", "", line.lower())
        heading = re.sub(r"[^a-z ]", "", heading).strip()
        if heading in _HEADING_LOOKUP:
            current = _HEADING_LOOKUP[heading]
        elif current:
            sections[current].append(line)
    return sections


def section_entries(lines: list[str], limit: int = 12) -> list[str]:
    entries = []
    for line in lines:
        cleaned = re.sub(r"\s+", " ", line).strip(" •\t")
        if len(cleaned) >= 3 and cleaned not in entries:
            entries.append(cleaned[:300])
        if len(entries) >= limit:
            break
    return entries
