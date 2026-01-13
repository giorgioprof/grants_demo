"""E2E tests for GraphQL authentication."""
import pytest
import time
from fastapi.testclient import TestClient


@pytest.mark.e2e
class TestGraphQLAuth:
    """Test GraphQL authentication flow."""

    def test_login_success(self, graphql_client: TestClient):
        """Test successful login with valid credentials."""
        query = """
        mutation Login($username: String!, $password: String!) {
            login(username: $username, password: $password) {
                token
                organization {
                    id
                    name
                    adminUsername
                }
            }
        }
        """
        
        variables = {
            "username": "org1_admin",
            "password": "pass"
        }
        
        response = graphql_client.post("/graphql", json={"query": query, "variables": variables})
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "login" in data["data"]
        assert "token" in data["data"]["login"]
        assert "organization" in data["data"]["login"]
        assert data["data"]["login"]["organization"]["name"] is not None

    def test_login_invalid_username(self, graphql_client: TestClient):
        """Test login with non-existent username."""
        query = """
        mutation Login($username: String!, $password: String!) {
            login(username: $username, password: $password) {
                token
                organization {
                    id
                    name
                }
            }
        }
        """
        
        variables = {
            "username": "nonexistent_user",
            "password": "pass"
        }
        
        response = graphql_client.post("/graphql", json={"query": query, "variables": variables})
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "Invalid credentials" in str(data["errors"])

    def test_login_invalid_password(self, graphql_client: TestClient):
        """Test login with wrong password."""
        query = """
        mutation Login($username: String!, $password: String!) {
            login(username: $username, password: $password) {
                token
                organization {
                    id
                    name
                }
            }
        }
        """
        
        variables = {
            "username": "org1_admin",
            "password": "wrong_password"
        }
        
        response = graphql_client.post("/graphql", json={"query": query, "variables": variables})
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "Invalid credentials" in str(data["errors"])

    def test_login_timing_attack_protection(self, graphql_client: TestClient):
        """Test that login timing is consistent for existing and non-existing users."""
        query = """
        mutation Login($username: String!, $password: String!) {
            login(username: $username, password: $password) {
                token
            }
        }
        """
        
        # Test with existing user
        start_time = time.time()
        response1 = graphql_client.post("/graphql", json={
            "query": query,
            "variables": {"username": "org1_admin", "password": "wrong_password"}
        })
        time1 = time.time() - start_time
        
        # Test with non-existing user
        start_time = time.time()
        response2 = graphql_client.post("/graphql", json={
            "query": query,
            "variables": {"username": "nonexistent_user", "password": "wrong_password"}
        })
        time2 = time.time() - start_time
        
        # Both should fail
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert "errors" in response1.json()
        assert "errors" in response2.json()
        
        # Timing should be similar (within 0.5 seconds)
        assert abs(time1 - time2) < 0.5

    def test_me_query_authenticated(self, graphql_client: TestClient, auth_headers_for_org):
        """Test getting current user info with authentication."""
        query = """
        query Me {
            me {
                id
                name
                description
                adminUsername
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "me" in data["data"]
        assert data["data"]["me"]["name"] is not None
        assert data["data"]["me"]["adminUsername"] == "org1_admin"

    def test_me_query_unauthenticated(self, graphql_client: TestClient):
        """Test getting current user info without authentication."""
        query = """
        query Me {
            me {
                id
                name
                description
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query})
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "Authentication required" in str(data["errors"])
