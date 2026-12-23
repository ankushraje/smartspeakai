from fastapi.testclient import TestClient

from app.core.config import Settings


def _signup(client: TestClient, email: str = "learner@example.com") -> str:
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": "password1", "display_name": "Asha"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["mock"] is True
    assert "Firebase" in body["mock_label"]
    return body["access_token"]


def test_health_reports_labelled_mocks(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["mocks"]["auth"] is True
    assert body["mocks"]["payments"] is True


def test_protected_route_requires_token(client: TestClient) -> None:
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthenticated"


def test_client_user_id_is_not_trusted(client: TestClient) -> None:
    token = _signup(client, "trusted@example.com")
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        params={"user_id": "00000000-0000-0000-0000-000000000099"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "trusted@example.com"


def test_onboarding_profile_round_trip(client: TestClient) -> None:
    token = _signup(client, "onboard@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    updated = client.patch(
        "/api/v1/users/me",
        headers=headers,
        json={
            "native_language_code": "mr",
            "learning_goal": "daily_conversation",
            "english_level": "beginner",
            "daily_goal_minutes": 10,
            "onboarding_completed": True,
        },
    )
    assert updated.status_code == 200, updated.text
    profile = updated.json()
    assert profile["native_language_code"] == "mr"
    assert profile["onboarding_completed"] is True
    assert profile["user_id"]


def test_languages_and_stored_lessons(client: TestClient) -> None:
    languages = client.get("/api/v1/languages")
    assert languages.status_code == 200
    codes = {item["code"] for item in languages.json()}
    assert {"en", "hi", "mr", "ta"} <= codes

    lessons = client.get("/api/v1/lessons")
    assert lessons.status_code == 200
    body = lessons.json()
    assert body["total"] >= 1
    lesson_id = body["items"][0]["id"]
    detail = client.get(f"/api/v1/lessons/{lesson_id}")
    assert detail.status_code == 200
    assert detail.json()["content_source"] == "stored_lesson"
    assert detail.json()["body"]


def test_placement_skip_is_not_a_score(client: TestClient) -> None:
    token = _signup(client, "place@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    questions = client.get("/api/v1/assessment/placement", headers=headers)
    assert questions.status_code == 200
    assert len(questions.json()) >= 1
    skipped = client.post("/api/v1/assessment/placement/skip", headers=headers)
    assert skipped.status_code == 200
    assert skipped.json()["is_estimate"] is True
    assert skipped.json()["estimated_level"] is None


def test_mock_ai_is_labelled_and_has_no_pronunciation_score(client: TestClient) -> None:
    token = _signup(client, "ai@example.com")
    response = client.post(
        "/api/v1/ai/translate",
        headers={"Authorization": f"Bearer {token}"},
        json={"text": "Mala English bolayla shikaycha aahe.", "preferred_language": "mr"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["mock"] is True
    assert body["pronunciation_score"] is None
    assert "No language model" in body["mock_label"]


def test_speech_and_storage_mocks_do_not_succeed(client: TestClient) -> None:
    token = _signup(client, "voice@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    speech = client.post("/api/v1/ai/transcribe", headers=headers)
    storage = client.post("/api/v1/speaking/uploads", headers=headers)
    assert speech.status_code == 503
    assert storage.status_code == 503
    assert "not configured" in speech.json()["error"]["message"]


def test_payment_mock_does_not_create_an_order_or_change_plan(client: TestClient) -> None:
    token = _signup(client, "pay@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    order = client.post("/api/v1/payments/create-order", headers=headers)
    assert order.status_code == 503
    current = client.get("/api/v1/subscriptions/current", headers=headers)
    assert current.status_code == 200
    assert current.json()["plan_code"] == "free"
    assert current.json()["mock"] is True
    plans = client.get("/api/v1/subscriptions/plans")
    assert plans.status_code == 200
    assert any(plan["code"] == "monthly" for plan in plans.json())
    assert "Not a final price" in plans.json()[0]["pricing_note"]


def test_production_rejects_mock_auth() -> None:
    settings = Settings(
        app_env="production",
        auth_provider="mock",
        mock_auth_secret="long-enough-secret",
        llm_provider="mock",
        stt_provider="mock",
        storage_provider="mock",
        payment_provider="mock",
    )
    try:
        settings.validate_runtime()
        raised = False
    except RuntimeError:
        raised = True
    assert raised


def test_dashboard_omits_invented_streak(client: TestClient) -> None:
    token = _signup(client, "dash@example.com")
    response = client.get("/api/v1/dashboard", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    body = response.json()
    assert body["streak_days"] is None
    assert body["sample_data"] is True
    assert body["continue_lesson"]["title"]
