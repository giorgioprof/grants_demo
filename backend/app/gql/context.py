"""GraphQL context with authentication."""
import logging

from sqlmodel.ext.asyncio.session import AsyncSession
from strawberry.fastapi import BaseContext

from app.services.organizations_service import OrganizationsService

logger = logging.getLogger(__name__)


class GraphQLContext(BaseContext):
    """GraphQL context with authenticated organization service."""

    def __init__(
        self,
        db: AsyncSession,
        org_service: OrganizationsService | None = None,
    ):
        """
        Initialize GraphQL context.
        
        Args:
            db: Database session
            org_service: OrganizationsService instance with authenticated organization (optional)
        """
        super().__init__()
        self.db = db
        self.org_service = org_service

