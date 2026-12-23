from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.db.session import get_db
from app.deps import get_current_user, get_profile
from app.models import AssessmentQuestion, User
from app.schemas import PlacementQuestion, PlacementResult, PlacementSubmit
from app.services import estimate_level

router = APIRouter(prefix="/assessment", tags=["assessment"])


@router.get("/placement", response_model=list[PlacementQuestion])
def placement_questions(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[PlacementQuestion]:
    _ = user
    rows = db.scalars(select(AssessmentQuestion).order_by(AssessmentQuestion.sort_order)).all()
    return [PlacementQuestion(id=row.id, prompt=row.prompt, options=list(row.options)) for row in rows]


@router.post("/placement/skip", response_model=PlacementResult)
def skip_placement(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> PlacementResult:
    profile = get_profile(user, db)
    profile.placement_status = "skipped"
    profile.placement_estimated_level = None
    db.commit()
    return PlacementResult(
        placement_status="skipped",
        estimated_level=None,
        message="Placement skipped. The level on your profile is the level you selected, not a test score.",
    )


@router.post("/placement/submit", response_model=PlacementResult)
def submit_placement(
    payload: PlacementSubmit,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PlacementResult:
    rows = db.scalars(select(AssessmentQuestion).order_by(AssessmentQuestion.sort_order)).all()
    if not rows:
        raise ApiError(503, "assessment_unavailable", "Placement questions are not available.")
    correct = 0
    for row in rows:
        chosen = payload.answers.get(str(row.id))
        if chosen is None:
            raise ApiError(422, "incomplete_assessment", "Answer every placement question, or choose I am not sure.")
        if chosen == row.correct_index:
            correct += 1
        elif chosen < 0 or chosen >= len(row.options):
            raise ApiError(422, "invalid_answer", "One of the answers is not a valid option.")
    estimated = estimate_level(correct, len(rows))
    profile = get_profile(user, db)
    profile.placement_status = "completed"
    profile.placement_estimated_level = estimated
    if profile.english_level is None:
        profile.english_level = estimated
    db.commit()
    return PlacementResult(
        placement_status="completed",
        estimated_level=estimated,
        correct_count=correct,
        question_count=len(rows),
        message="This level is an estimate from a short placement check, not a certified score.",
    )
