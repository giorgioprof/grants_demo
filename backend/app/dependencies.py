import logging
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.utilities import decode_jwt_token
from app.database.database import async_session
from app.repositories.organizations_repository import OrganizationsRepository
from app.services.organizations_service import OrganizationsService

logger = logging.getLogger(__name__)

oauth2_scheme = HTTPBearer(bearerFormat="bearer", auto_error=False)

async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session


async def check_authentication(
    auth: Annotated[HTTPAuthorizationCredentials, Depends(oauth2_scheme)],
) -> dict:
    """
    Validate JWT token from Authorization header.
    
    Args:
        auth: HTTPBearer credentials
        
    Returns:
        Decoded token payload
        
    Raises:
        HTTPException: If authentication fails
    """
    if auth is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization required"
        )
    if not auth.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization required"
        )

    return decode_jwt_token(auth.credentials)

async def get_organizations_repository(
    db: AsyncSession = Depends(get_session),
) -> OrganizationsRepository:
    """Get OrganizationsRepository instance."""
    return OrganizationsRepository(db)


async def get_organizations_service(
    token_data: dict = Depends(check_authentication),
    repo: OrganizationsRepository = Depends(get_organizations_repository),
) -> OrganizationsService:
    """
    Get OrganizationsService instance for authenticated organization.
    
    Uses existing JWT validation, extracts org_guid from claims,
    fetches organization from DB, and returns service instance.
    """
    # Extract org_guid from validated token payload
    org_guid = token_data.get("org_guid")
    if not org_guid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload: org_guid missing",
        )

    # Get organization from database
    organization = await repo.get_organization_by_guid(org_guid)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Organization not found",
        )

    # Create and return service
    return OrganizationsService(repository=repo, organization=organization)


async def get_organizations_service_optional(
    auth: HTTPAuthorizationCredentials | None = Depends(oauth2_scheme),
    repo: OrganizationsRepository = Depends(get_organizations_repository),
) -> OrganizationsService | None:
    """
    Get OrganizationsService if authenticated, None if not.
    This allows unauthenticated requests to work.
    """
    if not auth:
        return None
    
    try:
        # Use existing dependency for authentication
        return await get_organizations_service(
            token_data=await check_authentication(auth),
            repo=repo
        )
    except HTTPException:
        # Return None for any authentication errors
        return None

