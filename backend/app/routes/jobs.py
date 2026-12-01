import json
import sqlite3

from fastapi import APIRouter, Cookie, Depends, HTTPException, status

from app.database.session import get_db
from app.models import User
from app.routes.resumes import _optional_user

router = APIRouter(prefix="/jobs", tags=["career recommendations"])


@router.get("/recommendations")
def latest_recommendations(
    session_cookie: str | None = Cookie(default=None, alias="careerly_session"),
    db: sqlite3.Connection = Depends(get_db),
):
    user: User | None = _optional_user(session_cookie, db)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in to load saved career matches.")
    latest = db.execute(
        "SELECT details FROM analyses WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 1",
        (user.id,),
    )
    row = latest.fetchone()
    return {"roles": json.loads(row["details"]).get("recommendations", []) if row else []}
