import inspect
import logging

from fastapi import FastAPI
from sqladmin import Admin, ModelView

from app.admin import model_views as admin_views
from app.core.settings import settings
from app.database.database import engine

logger = logging.getLogger(__name__)


async def setup_sql_admin(app: FastAPI) -> None:
    admin = Admin(
        app,
        engine,
        templates_dir=f"{settings.BASE_DIR / 'admin' / 'templates'}",
    )

    # Discover models
    for _, obj in inspect.getmembers(admin_views):
        if inspect.isclass(obj) and issubclass(obj, ModelView) and obj is not ModelView:
            admin.add_view(obj)
