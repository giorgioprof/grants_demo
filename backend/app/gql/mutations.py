"""GraphQL mutations."""
import logging

import strawberry
from fastapi import HTTPException, status
from strawberry.types import Info

from app.core.utilities import create_access_token, hash_password, verify_password
from app.gql.context import GraphQLContext
from app.gql.types import AuthPayload, Grant, GrantComment, Organization, Tag
from app.repositories.organizations_repository import OrganizationsRepository

logger = logging.getLogger(__name__)

# Dummy password hash for timing attack protection
# This is computed once at module load time to avoid performance penalty
DUMMY_PASSWORD_HASH = hash_password("dummy_password_for_timing_protection")


@strawberry.type
class Mutation:
    @strawberry.mutation
    async def login(
        self,
        username: str,
        password: str,
        info: Info[GraphQLContext, None],
    ) -> AuthPayload:
        """
        Login mutation to authenticate organization admin users.
        Returns JWT token and organization info.
        """
        context: GraphQLContext = info.context

        # Use repository to find organization by admin username
        repo = OrganizationsRepository(context.db)
        organization = await repo.get_organization_by_username(username)

        # TIMING ATTACK PROTECTION:
        # Always perform password verification to prevent timing attacks
        # If organization doesn't exist, use a dummy hash for constant-time comparison
        stored_password = organization.admin_password if organization else DUMMY_PASSWORD_HASH

        # Verify password with constant-time comparison
        if not verify_password(password, stored_password) or not organization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        # Create JWT token with org_guid
        access_token = create_access_token(organization.guid)

        return AuthPayload(
            token=access_token,
            organization=Organization(
                id=organization.id,
                guid=organization.guid,
                name=organization.name,
                description=organization.description,
                admin_username=organization.admin_username,
                created_at=organization.created_at,
                updated_at=organization.updated_at,
            ),
        )

    @strawberry.mutation
    async def submit_grant_feedback(
        self,
        info: Info[GraphQLContext, None],
        grant_id: int,
        decision: str,
        comment: str | None = None,
    ) -> GrantComment:
        """
        Submit feedback for a grant (👍 THUMB_UP or 👎 THUMB_DOWN).
        Requires authentication.
        """
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        # Use service to submit feedback (comment defaults to empty string if None)
        grant_comment, grant_obj, tags = await context.org_service.submit_grant_feedback(
            grant_id=grant_id,
            decision=decision,
            comment=comment or '',
        )

        return GrantComment(
            id=grant_comment.id,
            guid=grant_comment.guid,
            organization_id=grant_comment.organization_id,
            grant_id=grant_comment.grant_id,
            decision=grant_comment.decision,
            comment=grant_comment.comment,
            status=grant_comment.status,
            created_at=grant_comment.created_at,
            updated_at=grant_comment.updated_at,
            grant=Grant(
                id=grant_obj.id,
                guid=grant_obj.guid,
                name=grant_obj.name,
                description=grant_obj.description,
                created_at=grant_obj.created_at,
                updated_at=grant_obj.updated_at,
                tags=[
                    Tag(
                        id=tag.id,
                        name=tag.name,
                        description=tag.description,
                        color=tag.color,
                    )
                    for tag in tags
                ],
            ),
        )

    @strawberry.mutation
    async def update_grant_status(
        self,
        info: Info[GraphQLContext, None],
        comment_id: int,
        status: str,
    ) -> GrantComment:
        """
        Update the status of a grant comment.
        Requires authentication and ownership of the comment.
        """
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        # Use service to update status
        updated_comment = await context.org_service.update_grant_status(
            comment_id=comment_id,
            new_status=status,
        )

        # Get the grant and tags for response
        grant_result = await context.org_service.get_grant_by_id(updated_comment.grant_id)
        if not grant_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Grant not found",
            )
        
        grant, tags = grant_result

        return GrantComment(
            id=updated_comment.id,
            guid=updated_comment.guid,
            organization_id=updated_comment.organization_id,
            grant_id=updated_comment.grant_id,
            decision=updated_comment.decision,
            comment=updated_comment.comment,
            status=updated_comment.status,
            created_at=updated_comment.created_at,
            updated_at=updated_comment.updated_at,
            grant=Grant(
                id=grant.id,
                guid=grant.guid,
                name=grant.name,
                description=grant.description,
                created_at=grant.created_at,
                updated_at=grant.updated_at,
                tags=[
                    Tag(
                        id=tag.id,
                        name=tag.name,
                        description=tag.description,
                        color=tag.color,
                    )
                    for tag in tags
                ],
            ),
        )

