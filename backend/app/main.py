import logging
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager

# import redis
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from starlette.middleware.sessions import SessionMiddleware

from app.admin.setup import setup_sql_admin
from app.core.settings import settings
from app.gql.schema import get_graphql_router
from app.middlewares import (
    LogRequestsMiddleware,
    RequestIDMiddleware,
    RequestResponseMiddleware,
)


# setup loggers
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
# get root logger
logger = logging.getLogger(__name__)


def setup_routers() -> None:
    # Add GraphQL router with context
    graphql_app = get_graphql_router()
    app.include_router(
        graphql_app,
        prefix="",
        dependencies=[],
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await setup_sql_admin(app)

    yield


def setup_middlewares() -> None:
    app.add_middleware(LogRequestsMiddleware)
    app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)
    app.add_middleware(RequestResponseMiddleware)

    # Add the middleware for rate limiting
    app.add_middleware(RequestIDMiddleware)


app = FastAPI(
    tittle="Grants Service",
    lifespan=lifespan,
    root_path=settings.ROOT_PATH
)


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {
                    "type": "value_error",
                    "loc": ["body"],
                    "msg": str(exc),
                    "input": None,
                }
            ]
        },
    )


@app.middleware("http")
async def add_scheme_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    if "X-Forwarded-Proto" in request.headers:
        request.scope["scheme"] = request.headers["X-Forwarded-Proto"]
    response = await call_next(request)
    return response


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all headers
)

setup_routers()
# redis_client = setup_redis()
setup_middlewares()


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> dict[str, str]:
    """Health check endpoint for Docker and monitoring."""
    return {"status": "healthy", "service": "grants_dashboard"}


@app.get("/healthz", status_code=status.HTTP_200_OK)
async def perform_healthcheck() -> dict[str, str]:
    return {"healthcheck": "ok"}


@app.get("/readiness", status_code=status.HTTP_200_OK)
async def perform_readiness() -> dict[str, str]:
    return {"readiness": "ok"}
