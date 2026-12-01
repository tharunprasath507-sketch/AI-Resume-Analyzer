from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class User:
    id: int
    name: str
    email: str
    password_hash: str


@dataclass(frozen=True)
class AnalysisRecord:
    id: int
    user_id: int
    filename: str
    score: int
    details: dict[str, Any]
    created_at: datetime
