from fastapi import APIRouter, Depends

from app.core.errors import ApiError
from app.deps import get_current_user
from app.models import User
from app.schemas import MessageResponse, MockAiRequest, MockAiResponse
from app.services import mock_ai_reply

router = APIRouter(tags=["mocks"])


@router.post("/ai/translate", response_model=MockAiResponse)
@router.post("/ai/correct", response_model=MockAiResponse)
@router.post("/ai/chat", response_model=MockAiResponse)
def mock_ai(payload: MockAiRequest, user: User = Depends(get_current_user)) -> MockAiResponse:
    _ = user
    data = mock_ai_reply(payload.text, payload.mode, payload.preferred_language)
    return MockAiResponse(**{key: data[key] for key in MockAiResponse.model_fields})


@router.post("/ai/transcribe", response_model=MessageResponse)
def mock_transcribe(user: User = Depends(get_current_user)) -> MessageResponse:
    _ = user
    raise ApiError(
        503,
        "speech_to_text_not_configured",
        "Development mock: speech-to-text is not configured. No recording was transcribed, and no pronunciation score was created.",
    )


@router.post("/speaking/uploads", response_model=MessageResponse)
def mock_storage(user: User = Depends(get_current_user)) -> MessageResponse:
    _ = user
    raise ApiError(
        503,
        "storage_not_configured",
        "Development mock: object storage is not configured. The recording was not stored.",
    )


@router.post("/payments/create-order", response_model=MessageResponse)
@router.post("/payments/verify", response_model=MessageResponse)
@router.post("/payments/webhook", response_model=MessageResponse)
@router.post("/subscriptions/cancel", response_model=MessageResponse)
def mock_payments() -> MessageResponse:
    raise ApiError(
        503,
        "payments_not_configured",
        "Development mock: Razorpay and Google Play Billing are not configured. No order was created and no entitlement was changed.",
    )


@router.get("/payments/history")
def payment_history(user: User = Depends(get_current_user)) -> dict:
    _ = user
    return {
        "items": [],
        "page": 1,
        "page_size": 20,
        "total": 0,
        "mock": True,
        "mock_label": "Development mock: payment history is empty because checkout is not configured.",
    }
