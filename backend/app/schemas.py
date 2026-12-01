from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Name must contain at least one non-space character.")
        return normalized


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class ScoreItem(BaseModel):
    label: str
    points: int
    max_points: int
    explanation: str


class JobRecommendation(BaseModel):
    title: str
    description: str
    match_percentage: int = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    skills_to_learn: list[str]


class AnalysisResponse(BaseModel):
    id: int | None
    filename: str
    created_at: datetime
    score: int = Field(ge=0, le=100)
    score_label: str
    score_explanation: str
    score_breakdown: list[ScoreItem]
    skills: list[str]
    education: list[str]
    experience: list[str]
    missing_skills: list[str]
    suggestions: list[str]
    recommendations: list[JobRecommendation]


class HistoryItem(BaseModel):
    id: int
    filename: str
    created_at: datetime
    score: int

    model_config = ConfigDict(from_attributes=True)
