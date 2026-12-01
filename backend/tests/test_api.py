from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.database.session import connect_database, get_db, initialize_database
from app.main import app
from app.routes import resumes as resumes_route
from app.schemas import AnalysisResponse


@pytest.fixture
def client(tmp_path):
    test_path = str(tmp_path / "test-api.sqlite3")
    initialize_database(test_path)

    def override_get_db():
        db = connect_database(test_path)
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    db = connect_database(test_path)
    try:
        db.execute("DROP TABLE analyses")
        db.execute("DROP TABLE users")
        db.commit()
    finally:
        db.close()


def test_registration_login_and_account_routes(client):
    registration = client.post(
        "/api/v1/auth/register",
        json={"name": "  Jordan Lee  ", "email": "Jordan@example.com", "password": "Valid-Passphrase-23"},
    )

    assert registration.status_code == 201
    assert registration.json()["name"] == "Jordan Lee"
    assert "httponly" in registration.headers["set-cookie"].lower()
    duplicate = client.post(
        "/api/v1/auth/register",
        json={"name": "Jordan Lee", "email": "jordan@example.com", "password": "Valid-Passphrase-23"},
    )
    assert duplicate.status_code == 409
    assert client.get("/api/v1/auth/me").json()["email"] == "jordan@example.com"
    assert client.get("/api/v1/resumes/history").json() == []
    assert client.get("/api/v1/jobs/recommendations").json() == {"roles": []}

    client.post("/api/v1/auth/logout")
    assert client.get("/api/v1/auth/me").status_code == 401
    login = client.post("/api/v1/auth/login", json={"email": "jordan@example.com", "password": "Valid-Passphrase-23"})
    assert login.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 200


def test_upload_rejects_unsupported_and_invalid_files(client):
    unsupported = client.post(
        "/api/v1/resumes/analyze",
        files={"file": ("resume.txt", b"not supported", "text/plain")},
    )
    invalid_pdf = client.post(
        "/api/v1/resumes/analyze",
        files={"file": ("resume.pdf", b"not a pdf", "application/pdf")},
    )
    oversized = client.post(
        "/api/v1/resumes/analyze",
        files={"file": ("resume.pdf", b"x" * (5 * 1024 * 1024 + 1), "application/pdf")},
    )

    assert unsupported.status_code == 415
    assert invalid_pdf.status_code == 422
    assert oversized.status_code == 413


def test_authenticated_analysis_is_saved_and_reloadable(client, monkeypatch):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Jordan Lee", "email": "jordan@example.com", "password": "Valid-Passphrase-23"},
    )
    monkeypatch.setattr(resumes_route, "extract_resume_text", lambda filename, content: "A parsed resume with enough useful text for testing.")

    def test_analysis(text, filename):
        return AnalysisResponse(
            id=None,
            filename=filename,
            created_at=datetime.now(timezone.utc),
            score=72,
            score_label="Good foundation",
            score_explanation="Test-only analysis response.",
            score_breakdown=[],
            skills=["python"],
            education=[],
            experience=[],
            missing_skills=[],
            suggestions=[],
            recommendations=[],
        )

    monkeypatch.setattr(resumes_route, "analyze_resume_text", test_analysis)
    response = client.post(
        "/api/v1/resumes/analyze",
        files={"file": ("resume.docx", b"test content", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["score"] == 72
    assert result["skills"] == ["python"]
    history = client.get("/api/v1/resumes/history").json()
    assert len(history) == 1
    assert history[0]["id"] == result["id"]
    saved = client.get(f"/api/v1/resumes/{result['id']}")
    assert saved.status_code == 200
    assert saved.json()["filename"] == "resume.docx"
