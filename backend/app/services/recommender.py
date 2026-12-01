from functools import lru_cache
import logging

from app.config import MODEL_NAME

logger = logging.getLogger(__name__)

JOB_ROLES = [
    {
        "title": "Data Analyst",
        "description": "Turns data into clear business insights through analysis, statistics, and visualization.",
        "skills": ["python", "sql", "excel", "statistics", "data analysis", "data visualization", "power bi"],
    },
    {
        "title": "Machine Learning Engineer",
        "description": "Builds and deploys machine learning systems, models, and data pipelines.",
        "skills": ["python", "machine learning", "scikit-learn", "pytorch", "sql", "docker", "aws"],
    },
    {
        "title": "Frontend Developer",
        "description": "Builds accessible, responsive user interfaces for web applications.",
        "skills": ["javascript", "typescript", "html", "css", "react", "git", "rest api"],
    },
    {
        "title": "Backend Developer",
        "description": "Designs reliable server-side applications, APIs, databases, and services.",
        "skills": ["python", "java", "sql", "postgresql", "rest api", "docker", "aws"],
    },
    {
        "title": "Cloud / DevOps Engineer",
        "description": "Automates cloud infrastructure, software delivery, and production operations.",
        "skills": ["aws", "azure", "docker", "kubernetes", "terraform", "linux", "ci/cd"],
    },
    {
        "title": "Product Manager",
        "description": "Connects customer needs, business goals, and engineering delivery to guide products.",
        "skills": ["communication", "leadership", "project management", "agile", "data analysis", "problem solving"],
    },
    {
        "title": "Digital Marketing Specialist",
        "description": "Plans and evaluates marketing campaigns, channels, content, and audience growth.",
        "skills": ["marketing", "data analysis", "excel", "communication", "tableau", "project management"],
    },
]


class ModelUnavailableError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _load_model():
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(MODEL_NAME, device="cpu")
    except (ImportError, OSError, RuntimeError, ValueError) as error:
        raise ModelUnavailableError(f"Unable to load the local model {MODEL_NAME}.") from error


def recommend_jobs(resume_text: str, extracted_skills: list[str], limit: int = 5) -> list[dict]:
    model = _load_model()
    role_texts = [
        f"{role['title']}. {role['description']} Required skills: {', '.join(role['skills'])}."
        for role in JOB_ROLES
    ]
    embeddings = model.encode([resume_text, *role_texts], normalize_embeddings=True)
    try:
        from sklearn.metrics.pairwise import cosine_similarity
    except (ImportError, OSError) as error:
        logger.warning("scikit-learn is unavailable; using PyTorch cosine similarity instead: %s", error)
        import torch

        vectors = torch.as_tensor(embeddings, dtype=torch.float32)
        semantic_scores = torch.nn.functional.cosine_similarity(vectors[0].unsqueeze(0), vectors[1:])
    else:
        semantic_scores = cosine_similarity([embeddings[0]], embeddings[1:])[0]
    resume_skills = set(extracted_skills)
    recommendations = []
    for role, semantic_score in zip(JOB_ROLES, semantic_scores, strict=True):
        matched = [skill for skill in role["skills"] if skill in resume_skills]
        missing = [skill for skill in role["skills"] if skill not in resume_skills]
        coverage = len(matched) / len(role["skills"])
        combined = 0.65 * max(0.0, float(semantic_score)) + 0.35 * coverage
        recommendations.append({
            "title": role["title"],
            "description": role["description"],
            "match_percentage": round(combined * 100),
            "matched_skills": matched,
            "missing_skills": missing,
            "skills_to_learn": missing[:5],
        })
    return sorted(recommendations, key=lambda item: item["match_percentage"], reverse=True)[:limit]
