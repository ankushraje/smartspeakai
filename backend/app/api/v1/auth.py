from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ApiError
from app.core.security import hash_password, issue_mock_token, verify_password
from app.db.session import get_db
from app.deps import get_current_user
from app.models import User, UserProfile
from app.schemas import ForgotPasswordRequest, LoginRequest, MessageResponse, SignupRequest, TokenResponse
from app.services import MOCK_AUTH_LABEL

router = APIRouter(prefix="/auth", tags=["auth"])


def _require_mock() -> None:
    settings = get_settings()
    if settings.auth_provider != "mock":
        raise ApiError(
            503,
            "firebase_not_configured",
            "Firebase Authentication is not configured on this server. Phase 1 local development uses labelled mock authentication.",
        )


@router.post("/signup", response_model=TokenResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> TokenResponse:
    _require_mock()
    existing = db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing is not None:
        raise ApiError(409, "email_taken", "An account with this email already exists.")
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        display_name=payload.display_name.strip(),
        auth_provider="mock",
        email_verified=False,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id))
    db.commit()
    return TokenResponse(access_token=issue_mock_token(user.id), mock=True, mock_label=MOCK_AUTH_LABEL)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    _require_mock()
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not user.password_hash or not verify_password(payload.password, user.password_hash):
        raise ApiError(401, "invalid_credentials", "Email or password is not correct.")
    if user.deletion_requested_at is not None:
        raise ApiError(403, "deletion_requested", "This account has a deletion request and cannot sign in.")
    return TokenResponse(access_token=issue_mock_token(user.id), mock=True, mock_label=MOCK_AUTH_LABEL)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(payload: ForgotPasswordRequest) -> MessageResponse:
    _require_mock()
    # Same response whether or not the email exists, and no message is sent.
    _ = payload.email
    return MessageResponse(
        message="If an account exists, a reset message would be sent after Firebase Authentication is configured.",
        mock=True,
        mock_label="Development mock: no email was sent because Firebase is not configured.",
    )


@router.post("/mock/verify-email", response_model=MessageResponse)
def mock_verify_email(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> MessageResponse:
    _require_mock()
    user.email_verified = True
    db.commit()
    return MessageResponse(
        message="Email marked verified for this local mock account.",
        mock=True,
        mock_label="Development mock: no verification email was sent.",
    )


@router.post("/logout", response_model=MessageResponse)
def logout(user: User = Depends(get_current_user)) -> MessageResponse:
    _ = user
    return MessageResponse(message="Signed out. Discard the session token on the client.", mock=True, mock_label=MOCK_AUTH_LABEL)
