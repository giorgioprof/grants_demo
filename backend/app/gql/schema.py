"""GraphQL schema setup."""
import logging

import strawberry
from fastapi import Depends, HTTPException, Request, status
from sqlmodel.ext.asyncio.session import AsyncSession
from strawberry.fastapi import GraphQLRouter

from app.core.utilities import decode_jwt_token
from app.dependencies import get_organizations_repository, get_organizations_service_optional, get_session
from app.gql.context import GraphQLContext
from app.gql.mutations import Mutation
from app.gql.queries import Query
from app.repositories.organizations_repository import OrganizationsRepository
from app.services.organizations_service import OrganizationsService

logger = logging.getLogger(__name__)

# Create the GraphQL schema
schema = strawberry.Schema(query=Query, mutation=Mutation)


async def get_optional_org_service(
    request: Request,
    org_service: OrganizationsService | None = Depends(get_organizations_service_optional),
) -> OrganizationsService | None:
    """
    Get OrganizationsService if authenticated, None if not.
    This allows unauthenticated requests (like login mutation) to work.
    """
    return org_service


async def get_context(
    request: Request,
    db: AsyncSession = Depends(get_session),
    org_service: OrganizationsService | None = Depends(get_optional_org_service),
) -> GraphQLContext:
    """
    Create GraphQL context with database session and optional authenticated organization service.
    
    Args:
        request: FastAPI request
        db: Database session
        org_service: OrganizationsService with authenticated organization (None if not authenticated)
        
    Returns:
        GraphQLContext instance
    """
    return GraphQLContext(db=db, org_service=org_service)


def get_graphql_router() -> GraphQLRouter:
    """Get the GraphQL router with playground enabled."""
    return GraphQLRouter(
        schema,
        graphiql=True,  # Enable GraphiQL playground
        path="/graphql",
        context_getter=get_context,
    )

