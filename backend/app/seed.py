"""Idempotent Phase 1 catalogue. Lesson text is original sample content for development."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AssessmentQuestion, Course, Language, LearningGoal, Lesson, Module, SubscriptionPlan

LANGUAGES = [
    ("en", "English", "English"),
    ("hi", "Hindi", "हिन्दी"),
    ("mr", "Marathi", "मराठी"),
    ("gu", "Gujarati", "ગુજરાતી"),
    ("ta", "Tamil", "தமிழ்"),
    ("te", "Telugu", "తెలుగు"),
    ("bn", "Bengali", "বাংলা"),
    ("kn", "Kannada", "ಕನ್ನಡ"),
    ("ml", "Malayalam", "മലയാളം"),
    ("pa", "Punjabi", "ਪੰਜਾਬੀ"),
]

GOALS = [
    ("daily_conversation", "Daily conversation"),
    ("workplace", "Workplace English"),
    ("interviews", "Interviews"),
    ("studies", "Studies"),
    ("travel", "Travel"),
    ("confidence", "Confidence"),
    ("general", "General English"),
]

QUESTIONS = [
    (
        "Choose the sentence that greets someone in the morning.",
        ["Good morning.", "Good night.", "See you yesterday.", "I morning."],
        0,
    ),
    (
        "Which sentence is correct?",
        ["She go to school.", "She goes to school.", "She going school.", "She gone school."],
        1,
    ),
    (
        "What do you say when you want someone to repeat a sentence?",
        ["Please say that again.", "Please said that again.", "Repeat you now yesterday.", "Again the say."],
        0,
    ),
    (
        "Choose the best reply to “How are you?”",
        ["I am fine, thank you.", "I fine thank.", "Yes I how.", "Are you how."],
        0,
    ),
    (
        "Which word is a polite request?",
        ["Give now.", "Please help me.", "You must.", "Help you me."],
        1,
    ),
]

LESSONS = [
    (
        "greetings",
        "Saying hello",
        "Practise a short, friendly greeting.",
        "Hello. My name is Asha.\nNice to meet you.\nHow are you today?\nI am fine, thank you.\n\nTry saying these lines slowly. A clear greeting is a good first step.",
        "beginner",
        5,
    ),
    (
        "introduce-yourself",
        "Introducing yourself",
        "Share your name, city, and one simple fact.",
        "I am from Pune.\nI am learning English for daily conversation.\nI practise for ten minutes each day.\n\nUse short sentences. You do not need long words to introduce yourself.",
        "beginner",
        8,
    ),
    (
        "asking-help",
        "Asking for help",
        "Ask a shopkeeper or classmate for help politely.",
        "Excuse me, can you help me?\nWhere is the bus stop?\nPlease say that again.\nThank you for your help.\n\n“Please” and “thank you” make a request sound polite.",
        "elementary",
        8,
    ),
    (
        "daily-routine",
        "A simple daily routine",
        "Describe morning habits with the present simple.",
        "I wake up at seven.\nI drink tea and read for a few minutes.\nThen I go to work or college.\nIn the evening I practise English.\n\nThe present simple describes habits: I wake, I drink, I go.",
        "elementary",
        10,
    ),
]


def seed_catalog(db: Session) -> None:
    if db.scalar(select(Language).limit(1)) is None:
        for index, (code, english_name, native_name) in enumerate(LANGUAGES):
            db.add(Language(code=code, english_name=english_name, native_name=native_name, sort_order=index))

    if db.scalar(select(LearningGoal).limit(1)) is None:
        for index, (code, label) in enumerate(GOALS):
            db.add(LearningGoal(code=code, label=label, sort_order=index))

    if db.scalar(select(AssessmentQuestion).limit(1)) is None:
        for index, (prompt, options, correct) in enumerate(QUESTIONS):
            db.add(AssessmentQuestion(prompt=prompt, options=options, correct_index=correct, sort_order=index))

    if db.scalar(select(Course).limit(1)) is None:
        course = Course(
            slug="everyday-foundations",
            title="Everyday English foundations",
            description="Short stored lessons for greetings, introductions, and simple daily English.",
            level="beginner",
            sort_order=1,
        )
        db.add(course)
        db.flush()
        module = Module(course_id=course.id, title="First conversations", sort_order=1)
        db.add(module)
        db.flush()
        for index, (slug, title, summary, body, level, minutes) in enumerate(LESSONS):
            db.add(
                Lesson(
                    module_id=module.id,
                    slug=slug,
                    title=title,
                    summary=summary,
                    body=body,
                    level=level,
                    estimated_minutes=minutes,
                    sort_order=index,
                )
            )

    if db.scalar(select(SubscriptionPlan).limit(1)) is None:
        plans = [
            ("free", "Free", "Ongoing", 0, ["Selected stored lessons", "Limited daily practice"]),
            ("monthly", "Monthly", "1 month", 199, ["Expanded practice", "More learning content"]),
            ("quarterly", "Quarterly", "3 months", 499, ["Expanded practice", "Longer access"]),
            ("yearly", "Yearly", "12 months", 1499, ["Expanded practice", "Longest listed access"]),
        ]
        for index, (code, name, duration, price, features) in enumerate(plans):
            db.add(
                SubscriptionPlan(
                    code=code,
                    name=name,
                    duration_label=duration,
                    illustrative_price_inr=price,
                    features=features,
                    sort_order=index,
                )
            )
    db.commit()
