import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from starlette.responses import Response

from app.config import API_PREFIX, APP_TITLE, APP_VERSION
from app.core.exceptions import ConflictError, NotFoundError
from app.routers import authors, books, loans
from app.schemas.health import HealthRead

logging.basicConfig(level=logging.INFO)
app = FastAPI(title=APP_TITLE, version=APP_VERSION)


@app.middleware("http")
async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    started = time.perf_counter()
    response = await call_next(request)
    elapsed = (time.perf_counter() - started) * 1000
    logging.getLogger("booknest").info(
        "%s %s %s %.2fms",
        request.method,
        request.url.path,
        response.status_code,
        elapsed,
    )
    response.headers["X-Process-Time-ms"] = f"{elapsed:.2f}"
    return response


app.include_router(books.router, prefix=API_PREFIX)
app.include_router(authors.router, prefix=API_PREFIX)
app.include_router(loans.router, prefix=API_PREFIX)


# Доменные ошибки превращаются в HTTP-ответы в одном месте, роутеры остаются тонкими.
@app.exception_handler(NotFoundError)
def handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
def handle_conflict(_: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})


@app.get("/health", response_model=HealthRead, status_code=status.HTTP_200_OK, tags=["Service"])
def health() -> dict[str, str]:
    return {"status": "ok"}
