from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

LEVELS = {"beginner", "elementary", "intermediate", "upper_intermediate", "advanced"}
GOALS = {
    "daily_conversation",
    "workplace",
    "interviews",
    "studies",
    "travel",
    "confidence",
    "general",
}
DAILY_MINUTES = {5, 10, 15, 20}


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=120)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    mock: bool
    mock_label: str | None = None


class MessageResponse(BaseModel):
    message: str
    mock: bool = False
    mock_label: str | None = None


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    native_language_code: str | None = None
    learning_goal: str | None = None
    english_level: str | None = None
    daily_goal_minutes: int | None = None
    onboarding_completed: bool | None = None

    @field_validator("learning_goal")
    @classmethod
    def _goal(cls, value: str | None) -> str | None:
        if value is not None and value not in GOALS:
            raise ValueError("Unknown learning goal.")
        return value

    @field_validator("english_level")
    @classmethod
    def _level(cls, value: str | None) -> str | None:
        if value is not None and value not in LEVELS:
            raise ValueError("Unknown English level.")
        return value

    @field_validator("daily_goal_minutes")
    @classmethod
    def _minutes(cls, value: int | None) -> int | None:
        if value is not None and value not in DAILY_MINUTES:
            raise ValueError("Daily goal must be 5, 10, 15, or 20 minutes.")
        return value


class ProfileResponse(BaseModel):
    user_id: UUID
    email: EmailStr
    display_name: str
    email_verified: bool
    role: str
    auth_provider: str
    native_language_code: str | None
    learning_goal: str | None
    english_level: str | None
    daily_goal_minutes: int | None
    placement_status: str
    placement_estimated_level: str | None
    placement_is_estimate: bool = True
    onboarding_completed: bool
    deletion_requested_at: datetime | None
    mock_auth: bool
    mock_label: str | None = None


class LanguageResponse(BaseModel):
    code: str
    english_name: str
    native_name: str


class GoalResponse(BaseModel):
    code: str
    label: str


class LessonSummary(BaseModel):
    id: UUID
    slug: str
    title: str
    summary: str
    level: str
    estimated_minutes: int


class ModuleResponse(BaseModel):
    id: UUID
    title: str
    lessons: list[LessonSummary]


class CourseSummary(BaseModel):
    id: UUID
    slug: str
    title: str
    description: str
    level: str
    lesson_count: int


class CourseDetail(CourseSummary):
    modules: list[ModuleResponse]


class LessonDetail(LessonSummary):
    body: str
    course_title: str
    module_title: str
    content_source: str = "stored_lesson"


class Page(BaseModel):
    items: list
    page: int
    page_size: int
    total: int


class PlacementQuestion(BaseModel):
    id: UUID
    prompt: str
    options: list[str]


class PlacementSubmit(BaseModel):
    answers: dict[str, int]


class PlacementResult(BaseModel):
    placement_status: str
    estimated_level: str | None
    correct_count: int | None = None
    question_count: int | None = None
    is_estimate: bool = True
    message: str


class PlanResponse(BaseModel):
    code: str
    name: str
    duration_label: str
    illustrative_price_inr: int
    features: list[str]
    pricing_note: str


class SubscriptionResponse(BaseModel):
    plan_code: str
    status: str
    mock: bool
    mock_label: str


class DashboardResponse(BaseModel):
    greeting_name: str
    english_level: str | None
    daily_goal_minutes: int | None
    streak_days: int | None
    streak_note: str
    continue_lesson: LessonSummary | None
    subscription: SubscriptionResponse
    sample_data: bool
    sample_data_label: str | None


class MockAiRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    mode: str = Field(default="translate", max_length=32)
    preferred_language: str | None = Field(default=None, max_length=16)


class GrammarPoint(BaseModel):
    title: str
    explanation: str


class ExampleSentence(BaseModel):
    english: str
    translation: str


class MockAiResponse(BaseModel):
    mock: bool
    mock_label: str
    detected_language: str
    original_text: str
    corrected_english: str
    translation: str
    explanation: str
    grammar_points: list[GrammarPoint]
    examples: list[ExampleSentence]
    practice_question: str
    level: str
    pronunciation_score: None = None
