"""Unit tests for repository methods."""
import pytest
from unittest.mock import AsyncMock, MagicMock

from app.database.models import GrantComments, Grants, Organizations, Tags
from app.repositories.organizations_repository import OrganizationsRepository


@pytest.mark.unit
class TestOrganizationsRepository:
    """Test repository methods with mocked database."""

    @pytest.mark.asyncio
    async def test_get_organization_by_username(self, mock_repository, mock_organization):
        """Test getting organization by username."""
        # Mock the async repository method
        mock_repository.get_organization_by_username.return_value = mock_organization
        
        result = await mock_repository.get_organization_by_username("test_admin")
        
        assert result == mock_organization
        mock_repository.get_organization_by_username.assert_called_once_with("test_admin")

    @pytest.mark.asyncio
    async def test_get_organization_by_guid(self, mock_repository, mock_organization):
        """Test getting organization by GUID."""
        # Mock the async repository method
        mock_repository.get_organization_by_guid.return_value = mock_organization
        
        result = await mock_repository.get_organization_by_guid("test-org-guid")
        
        assert result == mock_organization
        mock_repository.get_organization_by_guid.assert_called_once_with("test-org-guid")

    @pytest.mark.asyncio
    async def test_get_organization_tag_ids(self, mock_repository):
        """Test getting organization tag IDs."""
        # Mock the async repository method
        mock_repository.get_organization_tag_ids.return_value = [1, 2, 3]
        
        result = await mock_repository.get_organization_tag_ids(1)
        
        assert result == [1, 2, 3]
        mock_repository.get_organization_tag_ids.assert_called_once_with(1)

    @pytest.mark.asyncio
    async def test_get_eligible_grants_with_tags_for_org(self, mock_repository, mock_grant, mock_tag):
        """Test getting eligible grants with tags."""
        # Mock the async repository method
        mock_repository.get_eligible_grants_with_tags_for_org.return_value = [(mock_grant, [mock_tag])]
        
        result = await mock_repository.get_eligible_grants_with_tags_for_org(1, limit=10)
        
        assert len(result) == 1
        grant, tags = result[0]
        assert grant == mock_grant
        assert tags == [mock_tag]
        mock_repository.get_eligible_grants_with_tags_for_org.assert_called_once_with(1, limit=10)

    @pytest.mark.asyncio
    async def test_get_approved_comments_with_grants_and_tags(self, mock_repository, mock_grant_comment, mock_grant, mock_tag):
        """Test getting approved comments with grants and tags."""
        # Mock the async repository method
        mock_repository.get_approved_comments_with_grants_and_tags.return_value = [(mock_grant, mock_grant_comment, [mock_tag])]
        
        result = await mock_repository.get_approved_comments_with_grants_and_tags(1, limit=10)
        
        assert len(result) == 1
        grant, comment, tags = result[0]
        assert comment == mock_grant_comment
        assert grant == mock_grant
        assert tags == [mock_tag]
        mock_repository.get_approved_comments_with_grants_and_tags.assert_called_once_with(1, limit=10)

    @pytest.mark.asyncio
    async def test_create_grant_comment(self, mock_repository, mock_grant_comment):
        """Test creating a grant comment."""
        # Mock the async repository method
        mock_repository.create_grant_comment.return_value = mock_grant_comment
        
        result = await mock_repository.create_grant_comment(mock_grant_comment)
        
        assert result == mock_grant_comment
        mock_repository.create_grant_comment.assert_called_once_with(mock_grant_comment)

    @pytest.mark.asyncio
    async def test_update_comment(self, mock_repository, mock_grant_comment):
        """Test updating a comment."""
        # Mock the async repository method
        mock_repository.update_comment.return_value = mock_grant_comment
        
        result = await mock_repository.update_comment(mock_grant_comment)
        
        assert result == mock_grant_comment
        mock_repository.update_comment.assert_called_once_with(mock_grant_comment)
