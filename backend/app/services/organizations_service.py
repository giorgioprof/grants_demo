"""Service for Organizations business logic."""
import logging

from fastapi import HTTPException, status

from app.database.models import GrantComments, GrantStatus, Grants, Organizations, Tags
from app.repositories.organizations_repository import OrganizationsRepository

logger = logging.getLogger(__name__)


class OrganizationsService:
    """Service for Organizations business logic."""

    def __init__(
        self,
        repository: OrganizationsRepository,
        organization: Organizations,
    ):
        """
        Initialize with repository and authenticated organization.
        
        Args:
            repository: OrganizationsRepository instance
            organization: Authenticated organization
        """
        self.repository = repository
        self.org = organization

    async def get_grant_opportunities(self, limit: int | None = 10) -> list[tuple[Grants, list[Tags]]]:
        """
        Get grant opportunities for this organization (grants not yet reviewed).
        Only returns grants that have at least one matching tag with organization's tags.
        
        Args:
            limit: Maximum number of grants to return
            
        Returns:
            List of (Grant, [Tags]) tuples - only eligible grants
        """
        # Get eligible grants with tags in one single efficient query
        grants_with_tags = await self.repository.get_eligible_grants_with_tags_for_org(self.org.id, limit)
        
        if not grants_with_tags:
            logger.info(f"No available grants found for organization {self.org.name}")
            return []
        
        logger.info(f"Found {len(grants_with_tags)} available grants for organization {self.org.name}")
        return grants_with_tags

    async def search_grant_opportunities(self, search_term: str, limit: int | None = 10) -> list[tuple[Grants, list[Tags]]]:
        """
        Search grant opportunities by name for this organization.
        Only returns grants that match the search term AND have at least one matching tag.
        
        Args:
            search_term: Search term for grant name (case-insensitive substring match)
            limit: Maximum number of grants to return
            
        Returns:
            List of (Grant, [Tags]) tuples matching the search criteria
        """
        if not search_term or not search_term.strip():
            logger.info(f"Empty search term for organization {self.org.name}, returning all opportunities")
            return await self.get_grant_opportunities(limit)
        
        # Search eligible grants with tags
        grants_with_tags = await self.repository.search_eligible_grants_with_tags_for_org(
            self.org.id, search_term.strip(), limit
        )
        
        if not grants_with_tags:
            logger.info(f"No grants found for organization {self.org.name} with search term: {search_term}")
            return []
        
        logger.info(f"Found {len(grants_with_tags)} grants for organization {self.org.name} with search term: {search_term}")
        return grants_with_tags

    async def get_approved_grants(self, limit: int | None = 50) -> list[tuple[Grants, GrantComments, list[Tags]]]:
        """
        Get grants approved by this organization (THUMB_UP feedback).
        Only includes grants that were eligible (had matching tags).
        
        Args:
            limit: Maximum number of grants to return
            
        Returns:
            List of (Grant, GrantComment, [Tags]) tuples
        """
        # Get THUMB_UP comments with grants and tags in one efficient query
        return await self.repository.get_approved_comments_with_grants_and_tags(self.org.id, limit)

    async def get_grant_by_id(self, grant_id: int) -> tuple[Grants, list[Tags]] | None:
        """
        Get a single grant by ID with its tags.
        
        Args:
            grant_id: Grant ID
            
        Returns:
            (Grant, [Tags]) tuple or None if not found
        """
        return await self.repository.get_grant_with_tags_by_id(grant_id)

    async def submit_grant_feedback(
        self,
        grant_id: int,
        decision: str,
        comment: str,
    ) -> tuple[GrantComments, Grants, list[Tags]]:
        """
        Submit feedback for a grant.
        Organization can only comment on grants with matching tags.
        
        Args:
            grant_id: Grant ID
            decision: THUMB_UP or THUMB_DOWN
            comment: Feedback comment
            
        Returns:
            (GrantComments, Grant, [Tags]) tuple
            
        Raises:
            HTTPException: If grant not found, decision invalid, or grant not eligible
        """
        # Validate decision
        if decision not in ["THUMB_UP", "THUMB_DOWN"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Decision must be THUMB_UP or THUMB_DOWN",
            )

        # Check if grant exists and get it with tags
        grant_with_tags = await self.repository.get_grant_with_tags_by_id(grant_id)
        if not grant_with_tags:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Grant not found",
            )
        grant, _ = grant_with_tags

        # Get organization's tag IDs
        org_tag_ids = await self.repository.get_organization_tag_ids(self.org.id)
        
        if not org_tag_ids:
            logger.warning(f"Organization {self.org.name} has no tags, cannot comment on grants")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Organization has no tags. Cannot comment on grants.",
            )
        
        # Get grant's tag IDs (we already have the grant with tags)
        _, grant_tags = grant_with_tags
        grant_tag_ids = [tag.id for tag in grant_tags]
        
        # Check if there's at least one matching tag
        matching_tags = set(org_tag_ids).intersection(set(grant_tag_ids))
        
        if not matching_tags:
            logger.warning(
                f"Organization {self.org.name} (tags: {org_tag_ids}) "
                f"tried to comment on grant {grant_id} (tags: {grant_tag_ids}) with no matching tags"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not eligible to comment on this grant. "
                       "Grant must have at least one matching tag with your organization.",
            )
        
        logger.info(
            f"Organization {self.org.name} commenting on grant {grant_id}. "
            f"Matching tags: {matching_tags}"
        )

        # Create grant comment
        grant_comment = GrantComments(
            organization_id=self.org.id,
            grant_id=grant_id,
            decision=decision,
            comment=comment,
        )
        await self.repository.create_grant_comment(grant_comment)

        # Return grant with tags (we already have them)
        return (grant_comment, grant, grant_tags)

    async def update_grant_status(self, comment_id: int, new_status: str) -> GrantComments:
        """
        Update the status of a grant comment.
        Only the organization that created the comment can update it.
        
        Args:
            comment_id: GrantComment ID
            new_status: New status (APPLIED, REVIEWING, ACCEPTED, REJECTED)
            
        Returns:
            Updated GrantComments record
            
        Raises:
            HTTPException: If comment not found or not owned by this organization
        """
        
        # Validate status
        valid_statuses = [s.value for s in GrantStatus]
        if new_status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}",
            )
        
        # Get the comment
        comment = await self.repository.get_comment_by_id(comment_id)
        
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Grant comment not found",
            )
        
        # Verify comment belongs to this organization
        if comment.organization_id != self.org.id:
            logger.warning(
                f"Organization {self.org.name} (id: {self.org.id}) "
                f"tried to update comment {comment_id} owned by org {comment.organization_id}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own grant comments",
            )
        
        # Update status
        comment.status = new_status
        await self.repository.update_comment(comment)
        
        logger.info(
            f"Organization {self.org.name} updated comment {comment_id} "
            f"status to {new_status}"
        )
        
        return comment

