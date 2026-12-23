from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.db.session import get_db
from app.models import Course, LearningGoal, Language, Lesson, Module
from app.schemas import CourseDetail, CourseSummary, GoalResponse, LanguageResponse, LessonDetail, LessonSummary, ModuleResponse

router = APIRouter(tags=["catalog"])


@router.get("/languages", response_model=list[LanguageResponse])
def list_languages(db: Session = Depends(get_db)) -> list[LanguageResponse]:
    rows = db.scalars(select(Language).order_by(Language.sort_order)).all()
    return [LanguageResponse(code=row.code, english_name=row.english_name, native_name=row.native_name) for row in rows]


@router.get("/learning-goals", response_model=list[GoalResponse])
def list_goals(db: Session = Depends(get_db)) -> list[GoalResponse]:
    rows = db.scalars(select(LearningGoal).order_by(LearningGoal.sort_order)).all()
    return [GoalResponse(code=row.code, label=row.label) for row in rows]


@router.get("/courses")
def list_courses(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
) -> dict:
    total = db.scalar(select(func.count()).select_from(Course)) or 0
    courses = db.scalars(
        select(Course).options(selectinload(Course.modules).selectinload(Module.lessons)).order_by(Course.sort_order).offset((page - 1) * page_size).limit(page_size)
    ).all()
    items = []
    for course in courses:
        lesson_count = sum(len(module.lessons) for module in course.modules)
        items.append(
            CourseSummary(
                id=course.id,
                slug=course.slug,
                title=course.title,
                description=course.description,
                level=course.level,
                lesson_count=lesson_count,
            ).model_dump(mode="json")
        )
    return {"items": items, "page": page, "page_size": page_size, "total": total}


@router.get("/courses/{course_id}", response_model=CourseDetail)
def read_course(course_id: UUID, db: Session = Depends(get_db)) -> CourseDetail:
    course = db.scalar(
        select(Course).options(selectinload(Course.modules).selectinload(Module.lessons)).where(Course.id == course_id)
    )
    if course is None:
        raise ApiError(404, "not_found", "Course not found.")
    modules = []
    lesson_count = 0
    for module in course.modules:
        lessons = [
            LessonSummary(
                id=lesson.id,
                slug=lesson.slug,
                title=lesson.title,
                summary=lesson.summary,
                level=lesson.level,
                estimated_minutes=lesson.estimated_minutes,
            )
            for lesson in module.lessons
        ]
        lesson_count += len(lessons)
        modules.append(ModuleResponse(id=module.id, title=module.title, lessons=lessons))
    return CourseDetail(
        id=course.id,
        slug=course.slug,
        title=course.title,
        description=course.description,
        level=course.level,
        lesson_count=lesson_count,
        modules=modules,
    )


@router.get("/lessons")
def list_lessons(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
) -> dict:
    total = db.scalar(select(func.count()).select_from(Lesson)) or 0
    lessons = db.scalars(select(Lesson).order_by(Lesson.sort_order).offset((page - 1) * page_size).limit(page_size)).all()
    items = [
        LessonSummary(
            id=lesson.id,
            slug=lesson.slug,
            title=lesson.title,
            summary=lesson.summary,
            level=lesson.level,
            estimated_minutes=lesson.estimated_minutes,
        ).model_dump(mode="json")
        for lesson in lessons
    ]
    return {"items": items, "page": page, "page_size": page_size, "total": total}


@router.get("/lessons/{lesson_id}", response_model=LessonDetail)
def read_lesson(lesson_id: UUID, db: Session = Depends(get_db)) -> LessonDetail:
    lesson = db.scalar(select(Lesson).options(selectinload(Lesson.module).selectinload(Module.course)).where(Lesson.id == lesson_id))
    if lesson is None:
        raise ApiError(404, "not_found", "Lesson not found.")
    return LessonDetail(
        id=lesson.id,
        slug=lesson.slug,
        title=lesson.title,
        summary=lesson.summary,
        body=lesson.body,
        level=lesson.level,
        estimated_minutes=lesson.estimated_minutes,
        course_title=lesson.module.course.title,
        module_title=lesson.module.title,
    )
