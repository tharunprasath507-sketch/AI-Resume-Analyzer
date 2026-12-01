import sqlite3

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status

from app.config import ACCESS_TOKEN_MINUTES, COOKIE_SECURE
from app.database.session import get_db
from app.models import User
from app.schemas import LoginRequest, RegisterRequest, UserResponse
from app.services.security import create_access_token, decode_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])


def _set_session_cookie(response: Response, user_id: int) -> None:
    response.set_cookie(
        key="careerly_session",
        value=create_access_token(user_id),
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=ACCESS_TOKEN_MINUTES * 60,
        path="/",
    )


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, response: Response, db: sqlite3.Connection = Depends(get_db)):
    email = str(payload.email).lower()
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.")
    password_digest = hash_password(payload.password)
    try:
        cursor = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (payload.name, email, password_digest),
        )
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.") from error
    db.commit()
    user = User(id=cursor.lastrowid, name=payload.name, email=email, password_hash=password_digest)
    _set_session_cookie(response, user.id)
    return user


@router.post("/login", response_model=UserResponse)
def login(payload: LoginRequest, response: Response, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM users WHERE email = ?", (str(payload.email).lower(),)).fetchone()
    if not row or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email or password is incorrect.")
    user = User(id=row["id"], name=row["name"], email=row["email"], password_hash=row["password_hash"])
    _set_session_cookie(response, user.id)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    response.delete_cookie("careerly_session", path="/", httponly=True, secure=COOKIE_SECURE, samesite="lax")


@router.get("/me", response_model=UserResponse)
def current_user(
    session_cookie: str | None = Cookie(default=None, alias="careerly_session"),
    db: sqlite3.Connection = Depends(get_db),
):
    if not session_cookie:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in to view your account.")
    try:
        user_id = decode_access_token(session_cookie)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Your session is invalid or expired. Please sign in again.") from error
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Your account was not found. Please sign in again.")
    return User(id=row["id"], name=row["name"], email=row["email"], password_hash=row["password_hash"])
