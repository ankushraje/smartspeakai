from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, get_profile
from app.models import Lesson, SubscriptionPlan, User
from app.schemas import DashboardResponse, LessonSummary, PlanResponse, SubscriptionResponse
from app.services import MOCK_PAYMENT_LABEL, PRICING_NOTE

router = APIRouter(tags=["progress"])


def _free_subscription() -> SubscriptionResponse:
    return SubscriptionResponse(
        plan_code="free",
        status="active",
        mock=True,
        mock_label=MOCK_PAYMENT_LABEL,
    )


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> DashboardResponse:
    profile = get_profile(user, db)
    lesson = db.scalar(select(Lesson).order_by(Lesson.sort_order).limit(1))
    continue_lesson = None
    if lesson is not None:
        continue_lesson = LessonSummary(
            id=lesson.id,
            slug=lesson.slug,
            title=lesson.title,
            summary=lesson.summary,
            level=lesson.level,
            estimated_minutes=lesson.estimated_minutes,
        )
    return DashboardResponse(
        greeting_name=user.display_name,
        english_level=profile.english_level,
        daily_goal_minutes=profile.daily_goal_minutes,
        streak_days=None,
        streak_note="Streak tracking is not recorded yet. This is not a practice score.",
        continue_lesson=continue_lesson,
        subscription=_free_subscription(),
        sample_data=True,
        sample_data_label="Phase 1 dashboard. Streak and practice history are not tracked yet, so those figures are omitted rather than invented.",
    )


@router.get("/subscriptions/plans", response_model=list[PlanResponse])
def list_plans(db: Session = Depends(get_db)) -> list[PlanResponse]:
    rows = db.scalars(select(SubscriptionPlan).order_by(SubscriptionPlan.sort_order)).all()
    return [
        PlanResponse(
            code=row.code,
            name=row.name,
            duration_label=row.duration_label,
            illustrative_price_inr=row.illustrative_price_inr,
            features=list(row.features),
            pricing_note=PRICING_NOTE,
        )
        for row in rows
    ]


@router.get("/subscriptions/current", response_model=SubscriptionResponse)
def current_subscription(user: User = Depends(get_current_user)) -> SubscriptionResponse:
    _ = user
    return _free_subscription()
