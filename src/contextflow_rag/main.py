import logging
import uuid
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from contextflow_rag.api.routes import router
from contextflow_rag.core.exceptions import ApplicationError
from contextflow_rag.core.telemetry import event

logging.basicConfig(level=logging.INFO, format="%(message)s")
app = FastAPI(title="ContextFlow RAG", version="1.0.0")
app.include_router(router, prefix="/api/v1")


def failure(request: Request, status: int, code: str, message: str, headers=None):
    return JSONResponse(
        status_code=status,
        headers=headers,
        content={
            "error": {"code": code, "message": message, "request_id": request.state.request_id}
        },
    )


@app.middleware("http")
async def request_metadata(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    start = perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        event("request_failed", request_id=request.state.request_id, kind=type(exc).__name__)
        response = failure(request, 500, "internal_error", "Unexpected server error")
    response.headers["X-Request-ID"] = request.state.request_id
    event(
        "request",
        request_id=request.state.request_id,
        status=response.status_code,
        duration_ms=round((perf_counter() - start) * 1000, 1),
    )
    return response


@app.exception_handler(ApplicationError)
async def application_error(request: Request, exc: ApplicationError):
    return failure(request, exc.status_code, exc.code, str(exc))


@app.exception_handler(ValueError)
async def value_error(request: Request, exc: ValueError):
    return failure(request, 422, "invalid_request", "Check the request fields and supported limits")


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # Omit input values, which may contain private questions or tokens.
    fields = [".".join(str(part) for part in error["loc"]) for error in exc.errors()]
    return failure(request, 422, "validation_error", "Invalid fields: " + ", ".join(fields))


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return failure(request, exc.status_code, "http_error", str(exc.detail), exc.headers)


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError):
    event("database_unavailable", request_id=request.state.request_id, kind=type(exc).__name__)
    return failure(request, 503, "database_unavailable", "Database operation unavailable")
