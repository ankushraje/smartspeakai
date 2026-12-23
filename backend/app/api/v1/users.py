from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ApiError
from app.db.session import get_db
from app.deps import get_current_user, get_profile
from app.models import Language, User
from app.schemas import MessageResponse, ProfileResponse, ProfileUpdate
from app.services import MOCK_AUTH_LABEL

router = APIRouter(prefix="/users", tags=["users"])


def _profile_response(user: User, db: Session) -> ProfileResponse:
    profile = get_profile(user, db)
    settings = get_settings()
    mock = settings.auth_provider == "mock"
    return ProfileResponse(
        user_id=user.id,
        email=user.email,
        display_name=user.display_name,
        email_verified=user.email_verified,
        role=user.role,
        auth_provider=user.auth_provider,
        native_language_code=profile.native_language_code,
        learning_goal=profile.learning_goal,
        english_level=profile.english_level,
        daily_goal_minutes=profile.daily_goal_minutes,
        placement_status=profile.placement_status,
        placement_estimated_level=profile.placement_estimated_level,
        onboarding_completed=profile.onboarding_completed,
        deletion_requested_at=user.deletion_requested_at,
        mock_auth=mock,
        mock_label=MOCK_AUTH_LABEL if mock else None,
    )


@router.get("/me", response_model=ProfileResponse)
def read_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ProfileResponse:
    return _profile_response(user, db)


@router.patch("/me", response_model=ProfileResponse)
def update_me(
    payload: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = get_profile(user, db)
    if payload.display_name is not None:
        user.display_name = payload.display_name.strip()
    if payload.native_language_code is not None:
        language = db.get(Language, payload.native_language_code)
        if language is None:
            raise ApiError(422, "unknown_language", "Choose a supported language.")
        profile.native_language_code = payload.native_language_code
    if payload.learning_goal is not None:
        profile.learning_goal = payload.learning_goal
    if payload.english_level is not None:
        profile.english_level = payload.english_level
    if payload.daily_goal_minutes is not None:
        profile.daily_goal_minutes = payload.daily_goal_minutes
    if payload.onboarding_completed is not None:
        if payload.onboarding_completed and not (
            profile.native_language_code and profile.learning_goal and profile.english_level and profile.daily_goal_minutes
        ):
            raise ApiError(422, "onboarding_incomplete", "Save language, goal, level, and daily goal before finishing onboarding.")
        profile.onboarding_completed = payload.onboarding_completed
    db.commit()
    db.refresh(user)
    return _profile_response(user, db)


@router.post("/me/deletion-request", response_model=MessageResponse)
def request_deletion(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> MessageResponse:
    user.deletion_requested_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(
        message=(
            "Deletion request recorded. Sign-in is blocked for this account. "
            "Full data erasure processing is not finished in Phase 1."
        )
    )
