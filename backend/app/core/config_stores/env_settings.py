import os
from pathlib import Path

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings


class EnvSettings(BaseSettings):
    # Build paths inside the project like this: BASE_DIR / 'subdir'.
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent

    SERVER_NAME: str = "grants_dashboard"
    SERVER_BASE_URL: str = "http://localhost:8081"

    ROOT_PATH: str = ""

    DEBUG: bool = False

    SECRET_KEY: str = "klnmkn$%$%$RTGR&^%$#"

    # BACKEND_CORS_ORIGINS is a JSON-formatted list of origins
    # e.g: '["http://localhost", "http://localhost:4200", "http://localhost:3000", \
    # "http://localhost:8080", "http://local.dockertoolbox.tiangolo.com"]'
    BACKEND_CORS_ORIGINS: list[AnyHttpUrl] = []

    @field_validator("BACKEND_CORS_ORIGINS")
    def assemble_cors_origins(cls, v: str | list[str]) -> list[str] | str:  # noqa: N805
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, list | str):
            return v
        raise ValueError(v)

    ENV: str = os.getenv("ENV", "dev")

    JWT_SERVICE_SECRET: str = "secret"
    AUDIENCE: str | None = None

    # DB
    DATABASE_USER: str
    DATABASE_PASSWORD: str
    DATABASE_DB: str
    DATABASE_HOST: str

