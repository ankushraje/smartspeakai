"""Phase 1 provider interfaces. Live vendors are not called."""

MOCK_AUTH_LABEL = (
    "Development mock authentication. Firebase Authentication is not configured. "
    "This session is only for local development."
)
MOCK_AI_LABEL = (
    "Development mock AI response. No language model was called. "
    "This is not a live tutor result."
)
MOCK_PAYMENT_LABEL = (
    "Development mock entitlement. Razorpay and Google Play Billing are not configured. "
    "No payment was taken."
)
PRICING_NOTE = "Illustrative catalogue price for development. Not a final price, and checkout is not available."


def mock_ai_reply(text: str, mode: str, preferred_language: str | None) -> dict:
    language = preferred_language or "en"
    return {
        "mock": True,
        "mock_label": MOCK_AI_LABEL,
        "detected_language": language,
        "original_text": text,
        "corrected_english": text.strip(),
        "translation": text.strip(),
        "explanation": (
            "This explanation is a labelled development mock. "
            "A live tutor will explain the sentence after an AI provider is configured."
        ),
        "grammar_points": [
            {
                "title": "Mock grammar note",
                "explanation": "No grammar model ran. Use this screen to check layout and error handling only.",
            }
        ],
        "examples": [
            {
                "english": "I want to practise one short sentence.",
                "translation": "I want to practise one short sentence.",
            }
        ],
        "practice_question": "When live AI is configured, write one sentence about your day.",
        "level": "A1",
        "pronunciation_score": None,
        "mode": mode,
    }


def estimate_level(correct: int, total: int) -> str:
    if total <= 0:
        return "beginner"
    ratio = correct / total
    if ratio < 0.4:
        return "beginner"
    if ratio < 0.6:
        return "elementary"
    if ratio < 0.8:
        return "intermediate"
    return "upper_intermediate"
