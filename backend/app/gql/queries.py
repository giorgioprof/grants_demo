"""GraphQL queries."""
import logging

import strawberry
from fastapi import HTTPException, status
from strawberry.types import Info

from app.gql.context import GraphQLContext
from app.gql.types import Grant, GrantComment, GrantOpportunity, GrantWithFeedback, Organization, Tag

logger = logging.getLogger(__name__)


@strawberry.type
class Query:
    @strawberry.field
    async def me(
        self,
        info: Info[GraphQLContext, None],
    ) -> Organization:
        """Get the current authenticated organization."""
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )
        
        org = context.org_service.org
        return Organization(
            id=org.id,
            guid=org.guid,
            name=org.name,
            description=org.description,
            admin_username=org.admin_username,
            created_at=org.created_at,
            updated_at=org.updated_at,
        )

    @strawberry.field
    async def grant_opportunities(
        self,
        info: Info[GraphQLContext, None],
        limit: int | None = 10,
    ) -> list[GrantOpportunity]:
        """
        Get grant opportunities (card view).
        Returns grants that the organization hasn't given feedback on yet.
        Requires authentication.
        """
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        # Use service to get grant opportunities
        grants_with_tags = await context.org_service.get_grant_opportunities(limit)

        # Build response
        opportunities = []
        for grant, tags in grants_with_tags:
            opportunities.append(
                GrantOpportunity(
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
                    )
                )
            )

        return opportunities

    @strawberry.field
    async def search_grant_opportunities(
        self,
        info: Info[GraphQLContext, None],
        search_term: str,
        limit: int | None = 10,
    ) -> list[GrantOpportunity]:
        """
        Search grant opportunities by name.
        Returns grants matching the search term that the organization hasn't given feedback on yet.
        Only returns grants with at least one matching tag.
        Requires authentication.
        """
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        # Use service to search grant opportunities
        grants_with_tags = await context.org_service.search_grant_opportunities(search_term, limit)

        # Build response
        opportunities = []
        for grant, tags in grants_with_tags:
            opportunities.append(
                GrantOpportunity(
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
                    )
                )
            )

        return opportunities

    @strawberry.field
    async def all_grant_opportunities(
        self,
        info: Info[GraphQLContext, None],
        limit: int | None = 50,
    ) -> list[GrantWithFeedback]:
        """
        Get all grant opportunities with feedback (table view).
        Returns grants with 👍 THUMB_UP feedback from this organization.
        Requires authentication.
        """
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        # Use service to get approved grants
        grants_data = await context.org_service.get_approved_grants(limit)

        # Build response
        grants_with_feedback = []
        for grant, comment, tags in grants_data:
            grants_with_feedback.append(
                GrantWithFeedback(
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
                    comment=GrantComment(
                        id=comment.id,
                        guid=comment.guid,
                        organization_id=comment.organization_id,
                        grant_id=comment.grant_id,
                        decision=comment.decision,
                        comment=comment.comment,
                        status=comment.status,
                        created_at=comment.created_at,
                        updated_at=comment.updated_at,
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
                    ),
                )
            )

        return grants_with_feedback

    @strawberry.field
    async def grant(
        self,
        grant_id: int,
        info: Info[GraphQLContext, None],
    ) -> Grant | None:
        """Get a single grant by ID."""
        context: GraphQLContext = info.context
        
        if not context.org_service:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        # Use service to get grant
        result = await context.org_service.get_grant_by_id(grant_id)
        
        if not result:
            return None
        
        grant, tags = result

        return Grant(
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
        )

