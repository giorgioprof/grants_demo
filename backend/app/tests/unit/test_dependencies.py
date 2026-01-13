"""Unit tests for FastAPI dependencies."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.dependencies import (
    check_authentication,
    get_organizations_service,
    get_organizations_service_optional,
)
from app.services.organizations_service import OrganizationsService


@pytest.mark.unit
class TestDependencies:
    """Test FastAPI dependency functions."""

    @pytest.mark.asyncio
    async def test_check_authentication_valid(self, mock_http_credentials, mock_jwt_payload):
        """Test valid authentication."""
        with patch('app.dependencies.decode_jwt_token') as mock_decode:
            mock_decode.return_value = mock_jwt_payload
            
            result = await check_authentication(mock_http_credentials)
            
            assert result == mock_jwt_payload
            mock_decode.assert_called_once_with("test-jwt-token")

    @pytest.mark.asyncio
    async def test_check_authentication_invalid(self, mock_http_credentials):
        """Test invalid authentication."""
        with patch('app.dependencies.decode_jwt_token') as mock_decode:
            mock_decode.side_effect = HTTPException(status_code=401, detail="Invalid token")
            
            with pytest.raises(HTTPException) as exc_info:
                await check_authentication(mock_http_credentials)
            
            assert exc_info.value.status_code == 401
            assert "Invalid token" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_get_organizations_service(self, mock_repository, mock_organization, mock_jwt_payload):
        """Test getting organizations service with valid token."""
        # Mock repository method
        mock_repository.get_organization_by_guid.return_value = mock_organization
        
        result = await get_organizations_service(mock_jwt_payload, mock_repository)
        
        assert isinstance(result, OrganizationsService)
        assert result.org == mock_organization
        assert result.repository == mock_repository
        mock_repository.get_organization_by_guid.assert_called_once_with("test-org-guid")

    @pytest.mark.asyncio
    async def test_get_organizations_service_optional_with_auth(self, mock_repository, mock_organization, mock_jwt_payload, mock_http_credentials):
        """Test getting optional organizations service with authentication."""
        # Mock repository method
        mock_repository.get_organization_by_guid.return_value = mock_organization
        
        with patch('app.dependencies.check_authentication') as mock_check_auth:
            mock_check_auth.return_value = mock_jwt_payload
            
            result = await get_organizations_service_optional(
                auth=mock_http_credentials,
                repo=mock_repository
            )
            
            assert isinstance(result, OrganizationsService)
            assert result.org == mock_organization

    @pytest.mark.asyncio
    async def test_get_organizations_service_optional_without_auth(self, mock_repository):
        """Test getting optional organizations service without authentication."""
        # Mock no authentication credentials
        mock_credentials = None
        
        result = await get_organizations_service_optional(
            mock_credentials,
            repo=mock_repository
        )
        
        assert result is None
