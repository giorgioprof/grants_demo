"""Unit tests for authentication utilities."""
import pytest
from datetime import datetime, timedelta, UTC
from unittest.mock import patch

from app.core.utilities import (
    create_access_token,
    decode_jwt_token,
    hash_password,
    verify_password,
)


@pytest.mark.unit
class TestAuthUtilities:
    """Test authentication utility functions."""

    def test_hash_password(self):
        """Test password hashing works correctly."""
        password = "test_password_123"
        hashed = hash_password(password)
        
        # Should be different from original
        assert hashed != password
        # Should be a string
        assert isinstance(hashed, str)
        # Should start with argon2 identifier
        assert hashed.startswith("$argon2")

    def test_verify_password_correct(self):
        """Test correct password verification."""
        password = "test_password_123"
        hashed = hash_password(password)
        
        # Should return True for correct password
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """Test incorrect password verification."""
        password = "test_password_123"
        wrong_password = "wrong_password_456"
        hashed = hash_password(password)
        
        # Should return False for incorrect password
        assert verify_password(wrong_password, hashed) is False

    def test_create_access_token(self):
        """Test JWT token creation."""
        org_guid = "test-org-guid-123"
        token = create_access_token(org_guid)
        
        # Should be a string
        assert isinstance(token, str)
        # Should have 3 parts (header.payload.signature)
        assert len(token.split('.')) == 3

    def test_create_access_token_with_expiry(self):
        """Test JWT token creation with custom expiry."""
        org_guid = "test-org-guid-123"
        expires_delta = timedelta(minutes=5)
        token = create_access_token(org_guid, expires_delta)
        
        # Should be a string
        assert isinstance(token, str)
        # Should have 3 parts
        assert len(token.split('.')) == 3

    def test_decode_jwt_token_valid(self):
        """Test valid JWT token decoding."""
        org_guid = "test-org-guid-123"
        token = create_access_token(org_guid)
        
        # Should decode successfully
        payload = decode_jwt_token(token)
        
        # Should contain org_guid
        assert payload["org_guid"] == org_guid
        # Should have exp and iat
        assert "exp" in payload
        assert "iat" in payload

    def test_decode_jwt_token_expired(self):
        """Test expired JWT token rejection."""
        org_guid = "test-org-guid-123"
        # Create token with past expiry
        with patch('app.core.utilities.datetime') as mock_datetime:
            mock_datetime.now.return_value = datetime(2020, 1, 1, tzinfo=UTC)
            mock_datetime.UTC = UTC
            token = create_access_token(org_guid)
        
        # Should raise HTTPException for expired token
        with pytest.raises(Exception):  # HTTPException from FastAPI
            decode_jwt_token(token)

    def test_decode_jwt_token_invalid(self):
        """Test invalid JWT token rejection."""
        invalid_token = "invalid.jwt.token"
        
        # Should raise HTTPException for invalid token
        with pytest.raises(Exception):  # HTTPException from FastAPI
            decode_jwt_token(invalid_token)

    def test_timing_attack_protection(self):
        """Test that password verification works with any hash."""
        # This test verifies that password verification can be used
        # for timing attack protection by always verifying against some hash
        password = "test_password"
        
        # Hash a dummy password
        dummy_hash = hash_password("dummy_password_for_timing_protection")
        
        # Should take similar time to verify against dummy hash
        start_time = datetime.now()
        result = verify_password(password, dummy_hash)
        end_time = datetime.now()
        
        # Should return False (password doesn't match dummy hash)
        assert result is False
        # Should complete in reasonable time (not hang)
        assert (end_time - start_time).total_seconds() < 2.0
