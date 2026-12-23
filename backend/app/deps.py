from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ApiError
from app.core.security import read_mock_token
from app.db.session import get_db
from app.models import User, UserProfile


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    settings = get_settings()
    if not authorization or not authorization.lower().startswith("bearer "):
        raise ApiError(401, "unauthenticated", "Sign in to continue.")
    token = authorization.split(" ", 1)[1].strip()
    if settings.auth_provider == "firebase":
        raise ApiError(
            503,
            "firebase_not_configured",
            "Firebase token verification is not available until Firebase Admin credentials are configured.",
        )
    user_id = read_mock_token(token)
    user = db.get(User, user_id)
    if user is None or user.deletion_requested_at is not None:
        raise ApiError(401, "unauthenticated", "Sign in to continue.")
    return user


def get_profile(user: User, db: Session) -> UserProfile:
    profile = db.get(UserProfile, user.id)
    if profile is None:
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile
