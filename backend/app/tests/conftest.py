"""Shared fixtures for all tests."""
import os
import sys
from datetime import datetime, UTC
from typing import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
from faker import Faker
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.models import GrantComments, GrantStatus, Grants, Organizations, Tags
from app.repositories.organizations_repository import OrganizationsRepository
from app.services.organizations_service import OrganizationsService

# Set these here to avoid EnvSettings breaking
# when imported in tests further below
os.environ["DATABASE_USER"] = ""
os.environ["DATABASE_PASSWORD"] = ""
os.environ["DATABASE_DB"] = ""
os.environ["DATABASE_HOST"] = ""
os.environ["JWT_SECRET_KEY"] = "test-secret-key"
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["JWT_EXPIRATION_MINUTES"] = "30"


@pytest.fixture
def fake() -> Faker:
    """Faker instance for generating test data."""
    return Faker()


@pytest.fixture
def mock_db_session() -> AsyncMock:
    """Mock database session."""
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def mock_organization(fake: Faker) -> Organizations:
    """Mock organization for testing."""
    return Organizations(
        id=1,
        guid="test-org-guid",
        name=fake.company(),
        description=fake.text(),
        admin_username="test_admin",
        admin_password="$argon2id$v=19$m=65536,t=3,p=4$test$test",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


@pytest.fixture
def mock_grant(fake: Faker) -> Grants:
    """Mock grant for testing."""
    return Grants(
        id=1,
        guid="test-grant-guid",
        name=fake.catch_phrase(),
        description=fake.text(),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


@pytest.fixture
def mock_tag(fake: Faker) -> Tags:
    """Mock tag for testing."""
    return Tags(
        id=1,
        name=fake.word(),
        description=fake.text(),
        color="#3498db",
    )


@pytest.fixture
def mock_grant_comment(mock_organization: Organizations, mock_grant: Grants) -> GrantComments:
    """Mock grant comment for testing."""
    return GrantComments(
        id=1,
        guid="test-comment-guid",
        organization_id=mock_organization.id,
        grant_id=mock_grant.id,
        decision="THUMB_UP",
        comment="Great grant opportunity!",
        status=GrantStatus.APPLIED,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


@pytest.fixture
def mock_repository(mock_db_session: AsyncMock) -> MagicMock:
    """Mock repository for testing."""
    repo = MagicMock(spec=OrganizationsRepository)
    repo.db = mock_db_session
    # Make all repository methods async mocks
    for attr in dir(OrganizationsRepository):
        if not attr.startswith('_') and callable(getattr(OrganizationsRepository, attr)):
            setattr(repo, attr, AsyncMock())
    return repo


@pytest.fixture
def mock_service(mock_organization: Organizations) -> OrganizationsService:
    """Mock service for testing."""
    repo = MagicMock(spec=OrganizationsRepository)
    # Make all repository methods async mocks
    for attr in dir(OrganizationsRepository):
        if not attr.startswith('_') and callable(getattr(OrganizationsRepository, attr)):
            setattr(repo, attr, AsyncMock())
    return OrganizationsService(repo, mock_organization)


@pytest.fixture
def mock_jwt_payload() -> dict:
    """Mock JWT payload for testing."""
    return {
        "org_guid": "test-org-guid",
        "exp": 1234567890,
        "iat": 1234567800,
    }


@pytest.fixture
def mock_http_credentials() -> MagicMock:
    """Mock HTTP authorization credentials."""
    credentials = MagicMock()
    credentials.scheme = "Bearer"
    credentials.credentials = "test-jwt-token"
    return credentials
