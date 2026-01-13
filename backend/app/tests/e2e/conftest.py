"""E2E test fixtures with SQLite database."""
import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.utilities import create_access_token
from app.database.fixtures.initial_data import get_fixtures
from app.database.models import Grants, GrantsTags, Organizations, OrganizationsTags, Tags
from app.main import app


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create SQLite in-memory database engine for testing."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    yield engine
    
    await engine.dispose()


@pytest_asyncio.fixture(scope="session")
async def test_session(test_engine):
    """Create test database session with fixtures."""
    async with AsyncSession(test_engine, expire_on_commit=False) as session:
        # Load fixtures once per module
        fixtures = await get_fixtures()
        
        # Add all fixtures in order
        for tag_data in fixtures["tags"]:
            session.add(Tags(**tag_data))
        await session.commit()
        
        for org_data in fixtures["organizations"]:
            session.add(Organizations(**org_data))
        await session.commit()
        
        for grant_data in fixtures["grants"]:
            session.add(Grants(**grant_data))
        await session.commit()
        
        for org_tag_data in fixtures["organization_tags"]:
            session.add(OrganizationsTags(**org_tag_data))
        await session.commit()
        
        for grant_tag_data in fixtures["grant_tags"]:
            session.add(GrantsTags(**grant_tag_data))
        await session.commit()
        
        yield session


@pytest.fixture(scope="session")
def test_app(test_session):
    """Create FastAPI test application with overridden database."""
    from app.dependencies import get_session
    
    async def override_get_session():
        yield test_session
    
    app.dependency_overrides[get_session] = override_get_session
    
    yield app
    
    # Cleanup
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def graphql_client(test_app):
    """Create GraphQL test client."""
    with TestClient(test_app) as client:
        yield client


@pytest.fixture(scope="session")
def auth_headers_for_org(graphql_client):
    """Create authentication headers by logging in via GraphQL."""
    login_mutation = """
    mutation Login($username: String!, $password: String!) {
        login(username: $username, password: $password) {
            token
        }
    }
    """
    
    response = graphql_client.post("/graphql", json={
        "query": login_mutation,
        "variables": {"username": "org1_admin", "password": "pass"}
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "login" in data["data"]
    token = data["data"]["login"]["token"]
    
    return {"Authorization": f"Bearer {token}"}