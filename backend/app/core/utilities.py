"""Common utilities for authentication and password hashing."""
import logging
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import HTTPException, status
from passlib.context import CryptContext

from app.core.settings import settings

logger = logging.getLogger(__name__)

# Password hashing context
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a password using Argon2.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password from database
        
    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(org_guid: str, expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token with org_guid claim.
    
    Args:
        org_guid: Organization GUID to encode in token
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT token
    """
    current_time = datetime.now(UTC)
    if expires_delta:
        expire = current_time + expires_delta
    else:
        expire = current_time + timedelta(hours=24)

    to_encode = {
        "org_guid": org_guid,
        "exp": expire,
        "iat": current_time,
        "nbf": current_time,
    }

    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SERVICE_SECRET,
        algorithm="HS256",
    )
    
    return encoded_jwt


def decode_jwt_token(token: str) -> dict:
    """
    Decode and validate a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded token payload
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        alg = 'HS256'  # Hardcod algorithm to avoid JWT header manipulation
   
        # Decode & verify token
        return jwt.decode(
            token,
            settings.JWT_SERVICE_SECRET,
            algorithms=[alg],
            audience=settings.AUDIENCE,
            options={
                "verify_aud": True if settings.AUDIENCE else False,
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token validation failed",
        ) from e

