import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.errors import ApiError, api_error_handler, error_body
from app.db.session import get_engine
from app.seed import seed_catalog
from sqlalchemy.orm import Session


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.validate_runtime()
    engine = get_engine()
    with Session(engine) as db:
        seed_catalog(db)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.add_exception_handler(ApiError, api_error_handler)

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request.state.request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
        response = await call_next(request)
        response.headers["x-request-id"] = request.state.request_id
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content=error_body(request, "validation_error", "Check the submitted fields."))

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content=error_body(request, "http_error", str(exc.detail)))

    @app.get("/health")
    def health() -> dict:
        current = get_settings()
        return {
            "status": "ok",
            "app": current.app_name,
            "environment": current.app_env,
            "auth_provider": current.auth_provider,
            "mocks": {
                "auth": current.auth_provider == "mock",
                "ai": current.llm_provider == "mock",
                "speech_to_text": current.stt_provider == "mock",
                "storage": current.storage_provider == "mock",
                "payments": current.payment_provider == "mock",
            },
        }

    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()
