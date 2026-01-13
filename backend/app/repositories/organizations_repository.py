"""Repository for Organizations data access."""
import logging

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.models import GrantComments, Grants, GrantsTags, Organizations, OrganizationsTags, Tags

logger = logging.getLogger(__name__)


class OrganizationsRepository:
    """Repository for Organizations database operations."""

    def __init__(self, db: AsyncSession):
        """Initialize with database session."""
        self.db = db

    async def get_organization_by_guid(self, guid: str) -> Organizations | None:
        """
        Get organization by GUID.
        
        Args:
            guid: Organization GUID
            
        Returns:
            Organization if found, None otherwise
        """
        result = await self.db.exec(
            select(Organizations).where(Organizations.guid == guid)
        )
        return result.first()

    async def get_organization_by_username(self, username: str) -> Organizations | None:
        """
        Get organization by admin username.
        
        Args:
            username: Admin username
            
        Returns:
            Organization if found, None otherwise
        """
        result = await self.db.exec(
            select(Organizations).where(Organizations.admin_username == username)
        )
        return result.first()

    async def get_organization_by_id(self, org_id: int) -> Organizations | None:
        """
        Get organization by ID.
        
        Args:
            org_id: Organization ID
            
        Returns:
            Organization if found, None otherwise
        """
        return await self.db.get(
            Organizations, org_id
        )

    async def get_organization_tag_ids(self, org_id: int) -> list[int]:
        """Get organization's tag IDs."""
        result = await self.db.exec(
            select(OrganizationsTags.tag_id).where(OrganizationsTags.organization_id == org_id)
        )
        return result.all()

    async def get_commented_grant_ids(self, org_id: int) -> list[int]:
        """Get grant IDs that organization has commented on."""
        result = await self.db.exec(
            select(GrantComments.grant_id).where(GrantComments.organization_id == org_id)
        )
        return result.all()

    async def get_eligible_grant_ids(self, org_tag_ids: list[int]) -> list[int]:
        """Get grant IDs that have at least one matching tag with org's tags."""
        if not org_tag_ids:
            return []
        
        result = await self.db.exec(
            select(GrantsTags.grant_id)
            .where(GrantsTags.tag_id.in_(org_tag_ids))
            .distinct()
        )
        return result.all()

    async def get_available_grant_ids(self, org_tag_ids: list[int], commented_grant_ids: list[int], limit: int | None = None) -> list[int]:
        """Get grant IDs that are eligible and not yet commented on."""
        if not org_tag_ids:
            return []
        
        # Get eligible grants that haven't been commented on
        query = (
            select(GrantsTags.grant_id)
            .where(
                GrantsTags.tag_id.in_(org_tag_ids),
                ~GrantsTags.grant_id.in_(commented_grant_ids) if commented_grant_ids else True
            )
            .distinct()
        )
        
        if limit:
            query = query.limit(limit)
        
        result = await self.db.exec(query)
        return result.all()

    async def get_eligible_grants_with_tags_for_org(self, org_id: int, limit: int | None = None) -> list[tuple[Grants, list[Tags]]]:
        """Get grants with matching tags that org hasn't commented on, with tags in one query."""
        # Get org's tag IDs
        org_tag_ids = await self.get_organization_tag_ids(org_id)
        if not org_tag_ids:
            return []
        
        # Get commented grant IDs
        commented_grant_ids = await self.get_commented_grant_ids(org_id)
        
        # Get eligible grant IDs first
        eligible_grant_ids = await self.get_available_grant_ids(org_tag_ids, commented_grant_ids, limit)
        if not eligible_grant_ids:
            return []
        
        # Get grants with their tags in one query
        return await self.get_grants_with_tags_by_ids(eligible_grant_ids)

    async def search_eligible_grants_with_tags_for_org(self, org_id: int, search_term: str, limit: int | None = None) -> list[tuple[Grants, list[Tags]]]:
        """
        Search eligible grants by name with tag matching.
        Returns grants that match the search term AND have at least one matching tag with the org.
        Excludes grants already commented on by the organization.
        
        Args:
            org_id: Organization ID
            search_term: Search term for grant name (case-insensitive substring match)
            limit: Maximum number of grants to return
            
        Returns:
            List of (Grant, [Tags]) tuples
        """
        # Get org's tag IDs
        org_tag_ids = await self.get_organization_tag_ids(org_id)
        if not org_tag_ids:
            return []
        
        # Get commented grant IDs
        commented_grant_ids = await self.get_commented_grant_ids(org_id)
        
        # Build query for eligible grants matching search term
        query = (
            select(GrantsTags.grant_id)
            .join(Grants, GrantsTags.grant_id == Grants.id)
            .where(
                GrantsTags.tag_id.in_(org_tag_ids),
                Grants.name.ilike(f"%{search_term}%"),  # Case-insensitive substring match
                ~GrantsTags.grant_id.in_(commented_grant_ids) if commented_grant_ids else True
            )
            .distinct()
        )
        
        if limit:
            query = query.limit(limit)
        
        result = await self.db.exec(query)
        eligible_grant_ids = result.all()
        
        if not eligible_grant_ids:
            return []
        
        # Get grants with their tags in one query
        return await self.get_grants_with_tags_by_ids(eligible_grant_ids)

    async def get_grants_by_ids(self, grant_ids: list[int], limit: int | None = None) -> list[Grants]:
        """Get grants by IDs."""
        if not grant_ids:
            return []
        
        query = select(Grants).where(Grants.id.in_(grant_ids))
        if limit:
            query = query.limit(limit)
        
        result = await self.db.exec(query)
        return result.all()

    async def get_grants_with_tags_by_ids(self, grant_ids: list[int], limit: int | None = None) -> list[tuple[Grants, list[Tags]]]:
        """Get grants with their tags in one efficient query."""
        if not grant_ids:
            return []
        
        # Single query to get grants with their tags
        query = (
            select(Grants, Tags)
            .join(GrantsTags, Grants.id == GrantsTags.grant_id)
            .join(Tags, GrantsTags.tag_id == Tags.id)
            .where(Grants.id.in_(grant_ids))
        )
        
        if limit:
            query = query.limit(limit)
        
        result = await self.db.exec(query)
        grant_tag_pairs = result.all()
        
        if not grant_tag_pairs:
            return []
        
        # Group tags by grant
        grants_with_tags = {}
        for grant, tag in grant_tag_pairs:
            if grant.id not in grants_with_tags:
                grants_with_tags[grant.id] = (grant, [])
            grants_with_tags[grant.id][1].append(tag)
        
        return list(grants_with_tags.values())

    async def get_grant_tags(self, grant_id: int) -> list[Tags]:
        """Get tags for a grant."""
        result = await self.db.exec(
            select(Tags).join(GrantsTags).where(GrantsTags.grant_id == grant_id)
        )
        return result.all()

    async def get_grant_by_id(self, grant_id: int) -> Grants | None:
        """Get grant by ID."""
        return await self.db.get(Grants, grant_id)

    async def get_grant_with_tags_by_id(self, grant_id: int) -> tuple[Grants, list[Tags]] | None:
        """Get grant with tags by ID."""
        grant = await self.db.get(Grants, grant_id)
        if not grant:
            return None
        
        tags = await self.get_grant_tags(grant_id)
        return (grant, tags)

    async def get_approved_comments_with_grants_and_tags(self, org_id: int, limit: int | None = None) -> list[tuple[GrantComments, Grants, list[Tags]]]:
        """Get THUMB_UP comments with their grants and tags in one query."""
        # Single query to get comments, grants, and tags all at once
        query = (
            select(GrantComments, Grants, Tags)
            .join(Grants, GrantComments.grant_id == Grants.id)
            .join(GrantsTags, Grants.id == GrantsTags.grant_id)
            .join(Tags, GrantsTags.tag_id == Tags.id)
            .where(
                GrantComments.organization_id == org_id,
                GrantComments.decision == "THUMB_UP",
            )
            .order_by(GrantComments.created_at.desc())
        )
        if limit:
            query = query.limit(limit)
        
        result = await self.db.exec(query)
        comment_grant_tag_triples = result.all()
        
        if not comment_grant_tag_triples:
            return []
        
        # Group by comment-grant pairs
        grouped = {}
        for comment, grant, tag in comment_grant_tag_triples:
            key = (comment.id, grant.id)
            if key not in grouped:
                grouped[key] = (grant, comment, [])
            grouped[key][2].append(tag)
        
        return list(grouped.values())

    async def get_grant_tags_by_ids(self, grant_ids: list[int]) -> dict[int, list[Tags]]:
        """Get tags for multiple grants."""
        if not grant_ids:
            return {}
        
        result = await self.db.exec(
            select(Tags, GrantsTags.grant_id)
            .join(GrantsTags)
            .where(GrantsTags.grant_id.in_(grant_ids))
        )
        
        grant_tags = {}
        for tag, grant_id in result.all():
            if grant_id not in grant_tags:
                grant_tags[grant_id] = []
            grant_tags[grant_id].append(tag)
        
        return grant_tags

    async def get_grant_tag_ids(self, grant_id: int) -> list[int]:
        """Get grant's tag IDs."""
        result = await self.db.exec(
            select(GrantsTags.tag_id).where(GrantsTags.grant_id == grant_id)
        )
        return result.all()

    async def create_grant_comment(self, comment: GrantComments) -> GrantComments:
        """Create a grant comment."""
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def get_comment_by_id(self, comment_id: int) -> GrantComments | None:
        """Get comment by ID."""
        return await self.db.get(GrantComments, comment_id)

    async def update_comment(self, comment: GrantComments) -> GrantComments:
        """Update a comment."""
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

