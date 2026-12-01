import json
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Cookie, Depends, File, HTTPException, UploadFile, status

from app.config import MAX_UPLOAD_SIZE
from app.database.session import get_db
from app.models import User
from app.schemas import AnalysisResponse, HistoryItem
from app.services.analyzer import analyze_resume_text
from app.services.recommender import ModelUnavailableError
from app.services.resume_parser import ResumeParseError, extract_resume_text
from app.services.security import decode_access_token

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/resumes", tags=["resumes"])


def _optional_user(session_cookie: str | None, db: sqlite3.Connection) -> User | None:
    if not session_cookie:
        return None
    try:
        user_id = decode_access_token(session_cookie)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Your session is invalid or expired. Please sign in again.") from error
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Your account was not found. Please sign in again.")
    return User(id=row["id"], name=row["name"], email=row["email"], password_hash=row["password_hash"])


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    session_cookie: str | None = Cookie(default=None, alias="careerly_session"),
    db: sqlite3.Connection = Depends(get_db),
):
    filename = Path(file.filename or "").name
    if Path(filename).suffix.lower() not in {".pdf", ".docx"}:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only PDF and DOCX resumes are supported.")
    content = await file.read(MAX_UPLOAD_SIZE + 1)
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="The uploaded file exceeds the 5 MB limit.")
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The uploaded file is empty.")
    try:
        text = extract_resume_text(filename, content)
    except ResumeParseError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    user = _optional_user(session_cookie, db)
    try:
        result = analyze_resume_text(text, filename)
    except ModelUnavailableError as error:
        logger.exception("Local resume analysis failed.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The local AI model is unavailable. Check network access on first use and ensure the configured model cache is writable.",
        ) from error

    if user:
        created_at = datetime.now(timezone.utc)
        cursor = db.execute(
            "INSERT INTO analyses (user_id, filename, score, details, created_at) VALUES (?, ?, ?, ?, ?)",
            (
                user.id,
                filename,
                result.score,
                json.dumps(result.model_dump(mode="json", exclude={"id", "filename", "created_at"})),
                created_at.isoformat(),
            ),
        )
        db.commit()
        result.id = cursor.lastrowid
        result.created_at = created_at
    return result


@router.get("/history", response_model=list[HistoryItem])
def analysis_history(
    session_cookie: str | None = Cookie(default=None, alias="careerly_session"),
    db: sqlite3.Connection = Depends(get_db),
):
    user = _optional_user(session_cookie, db)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in to view your analysis history.")
    return [
        dict(row)
        for row in db.execute(
            "SELECT id, filename, created_at, score FROM analyses WHERE user_id = ? ORDER BY created_at DESC, id DESC",
            (user.id,),
        ).fetchall()
    ]


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(
    analysis_id: int,
    session_cookie: str | None = Cookie(default=None, alias="careerly_session"),
    db: sqlite3.Connection = Depends(get_db),
):
    user = _optional_user(session_cookie, db)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in to view a saved analysis.")
    row = db.execute(
        "SELECT * FROM analyses WHERE id = ? AND user_id = ?",
        (analysis_id, user.id),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")
    details = json.loads(row["details"])
    details.update({"id": row["id"], "filename": row["filename"], "created_at": row["created_at"]})
    return AnalysisResponse.model_validate(details)
