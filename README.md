# SpeakSmart AI

Phase 1 foundation for an English-learning app. The temporary product name is SpeakSmart AI. Branding lives in `mobile/lib/core/config/brand.dart`.

This phase runs locally with PostgreSQL and **labelled development mocks**. It does not call Firebase, a live language model, speech-to-text, object storage, Razorpay, or Google Play Billing.

## What Phase 1 includes

- Flutter app shell: welcome, mock sign-up and login, onboarding, dashboard, stored lessons, profile editing
- FastAPI backend under `/api/v1`
- Local PostgreSQL schema and Alembic migration
- Seeded languages, learning goals, placement questions, one stored course, and illustrative subscription plans
- Labelled mocks for authentication, AI, speech-to-text, storage, and payments
- Tests, this README, and `.env.example` files with placeholders only

Later phases are not started: live Firebase, live AI, live transcription, real checkout, admin dashboard, deployment, and store release.

## Prerequisites

- Python 3.12
- PostgreSQL 16
- Flutter 3.50 or compatible stable SDK

## Local database

Create a local role and two databases. Choose your own local password. Do not reuse it as a production secret.

```bash
sudo -u postgres psql -c "CREATE USER speaksmart WITH PASSWORD 'replace-with-local-password' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE speaksmart OWNER speaksmart;"
sudo -u postgres psql -c "CREATE DATABASE speaksmart_test OWNER speaksmart;"
```

## Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

Edit `backend/.env`:

- Set `DATABASE_URL` and `TEST_DATABASE_URL` with your local role and password.
- Set `MOCK_AUTH_SECRET` to a long random local string. This signs development mock sessions only. It is not a Firebase key.
- Leave Firebase, LLM, speech, storage, and Razorpay values blank.
- Keep `AUTH_PROVIDER=mock` and the other providers on `mock` for Phase 1.

`APP_ENV=production` refuses mock authentication.

```bash
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check: `GET http://127.0.0.1:8000/health`

OpenAPI docs: `http://127.0.0.1:8000/docs`

The API seeds the catalogue on startup if the tables are empty.

### Backend tests

```bash
cd backend
source .venv/bin/activate
pytest
```

Tests use `TEST_DATABASE_URL`, recreate the test schema, and apply Alembic migrations.

## Flutter app

```bash
cd mobile
flutter pub get
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

For Flutter web during local development:

```bash
flutter run -d web-server --web-hostname 127.0.0.1 --web-port 8080 --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

`CORS_ORIGINS` in `backend/.env` must include the web origin.

On an Android emulator, `127.0.0.1` is the emulator itself. Use `http://10.0.2.2:8000` and allow cleartext only in debug builds.

```bash
cd mobile
flutter analyze
flutter test
```

## Mock behaviour

| Area | Phase 1 behaviour |
|---|---|
| Authentication | Local email and password. Responses say Firebase is not configured. The backend derives the user from the mock token and ignores a client-supplied user id. |
| AI tutor | Labelled mock JSON. No model is called. `pronunciation_score` is always null. |
| Speech-to-text and storage | Endpoints return 503. No recording is transcribed or stored. |
| Payments | Plan catalogue is served from PostgreSQL with illustrative prices. Checkout endpoints return 503 and do not activate a paid entitlement. Current plan stays the free mock entitlement. |

Forgot-password and email verification do not send email. Account deletion records a request and blocks sign-in. Full erasure is not finished in Phase 1.

## Configuration still required later

Do not invent values. Provide these only through local secret storage, never in the Flutter app:

- Firebase project, Authentication, Admin credentials, and later Cloud Messaging
- LLM provider key and model names
- Speech-to-text credentials
- Object storage
- Razorpay test and live keys, after the web versus in-app payment decision
- Google Play Console billing setup before Android digital subscriptions
- Hosting, domain, HTTPS, backups, and signing before any release

Copy placeholders from `backend/.env.example`. Never commit `backend/.env`.

## Deployment

Not done. This repository does not claim a staging deploy, production deploy, or store publication.
