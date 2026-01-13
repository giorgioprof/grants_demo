"""Unit tests for service methods."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from app.database.models import GrantComments, GrantStatus, Grants, Organizations, Tags
from app.services.organizations_service import OrganizationsService


@pytest.mark.unit
class TestOrganizationsService:
    """Test service methods with mocked repository."""

    @pytest.mark.asyncio
    async def test_get_grant_opportunities(self, mock_service, mock_grant, mock_tag):
        """Test getting grant opportunities."""
        # Mock repository method
        mock_service.repository.get_eligible_grants_with_tags_for_org.return_value = [(mock_grant, [mock_tag])]
        
        result = await mock_service.get_grant_opportunities(limit=10)
        
        assert len(result) == 1
        grant, tags = result[0]
        assert grant == mock_grant
        assert tags == [mock_tag]
        mock_service.repository.get_eligible_grants_with_tags_for_org.assert_called_once_with(1, 10)

    @pytest.mark.asyncio
    async def test_get_approved_grants(self, mock_service, mock_grant_comment, mock_grant, mock_tag):
        """Test getting approved grants."""
        # Mock repository method
        mock_service.repository.get_approved_comments_with_grants_and_tags.return_value = [(mock_grant_comment, mock_grant, [mock_tag])]
        
        result = await mock_service.get_approved_grants(limit=10)
        
        assert len(result) == 1
        comment, grant, tags = result[0]
        assert comment == mock_grant_comment
        assert grant == mock_grant
        assert tags == [mock_tag]
        mock_service.repository.get_approved_comments_with_grants_and_tags.assert_called_once_with(1, 10)

    @pytest.mark.asyncio
    async def test_submit_grant_feedback_valid(self, mock_service, mock_grant, mock_tag):
        """Test submitting grant feedback with valid matching tags."""
        # Mock repository methods
        mock_service.repository.get_organization_tag_ids.return_value = [1, 2]
        mock_service.repository.get_grant_with_tags_by_id.return_value = (mock_grant, [mock_tag])
        mock_service.repository.create_grant_comment.return_value = MagicMock()
        
        # Mock tag matching (grant tag ID 1 matches org tag ID 1)
        mock_tag.id = 1
        
        result = await mock_service.submit_grant_feedback(1, "THUMB_UP", "Great grant!")
        
        assert result is not None
        mock_service.repository.get_organization_tag_ids.assert_called_once_with(1)
        mock_service.repository.get_grant_with_tags_by_id.assert_called_once_with(1)
        mock_service.repository.create_grant_comment.assert_called_once()

    @pytest.mark.asyncio
    async def test_submit_grant_feedback_no_matching_tags(self, mock_service, mock_grant, mock_tag):
        """Test submitting grant feedback with no matching tags."""
        # Mock repository methods
        mock_service.repository.get_organization_tag_ids.return_value = [1, 2]
        mock_service.repository.get_grant_with_tags_by_id.return_value = (mock_grant, [mock_tag])
        
        # Mock no tag matching (grant tag ID 3 doesn't match org tag IDs 1, 2)
        mock_tag.id = 3
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await mock_service.submit_grant_feedback(1, "THUMB_UP", "Great grant!")
        
        assert exc_info.value.status_code == 403
        assert "not eligible" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_submit_grant_feedback_no_org_tags(self, mock_service, mock_grant, mock_tag):
        """Test submitting grant feedback when organization has no tags."""
        # Mock repository methods
        mock_service.repository.get_organization_tag_ids.return_value = []
        mock_service.repository.get_grant_with_tags_by_id.return_value = (mock_grant, [mock_tag])
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await mock_service.submit_grant_feedback(1, "THUMB_UP", "Great grant!")
        
        assert exc_info.value.status_code == 403
        assert "no tags" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_update_grant_status_valid(self, mock_service, mock_grant_comment):
        """Test updating grant status with valid ownership."""
        # Mock repository methods
        mock_service.repository.get_comment_by_id.return_value = mock_grant_comment
        mock_service.repository.update_comment.return_value = mock_grant_comment
        
        # Set comment to belong to the same organization
        mock_grant_comment.organization_id = mock_service.org.id
        
        result = await mock_service.update_grant_status(1, "REVIEWING")
        
        assert result == mock_grant_comment
        assert mock_grant_comment.status == "REVIEWING"
        mock_service.repository.get_comment_by_id.assert_called_once_with(1)
        mock_service.repository.update_comment.assert_called_once_with(mock_grant_comment)

    @pytest.mark.asyncio
    async def test_update_grant_status_wrong_org(self, mock_service, mock_grant_comment):
        """Test updating grant status with wrong organization ownership."""
        # Mock repository methods
        mock_service.repository.get_comment_by_id.return_value = mock_grant_comment
        
        # Set comment to belong to different organization
        mock_grant_comment.organization_id = 999
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await mock_service.update_grant_status(1, "REVIEWING")
        
        assert exc_info.value.status_code == 403
        assert "own grant comments" in str(exc_info.value.detail)
