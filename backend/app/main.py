import logging
import time

from fastapi import FastAPI, Request

from app.routers import authors, books


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("booknest")

app = FastAPI(
    title="BookNest API",
    description="REST API для управления книгами и авторами.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)

    duration = (time.perf_counter() - start_time) * 1000

    logger.info(
        "%s %s | %s | %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )

    return response


app.include_router(authors.router, prefix="/api")
app.include_router(books.router, prefix="/api")


@app.get("/", tags=["General"], summary="Информация об API")
def root():
    return {
        "message": "Welcome to BookNest API",
        "docs": "/docs",
    }