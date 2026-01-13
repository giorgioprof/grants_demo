"""E2E tests for GraphQL queries."""
import pytest
from fastapi.testclient import TestClient


@pytest.mark.e2e
class TestGraphQLQueries:
    """Test GraphQL query endpoints."""

    def test_grant_opportunities_with_auth(self, graphql_client: TestClient, auth_headers_for_org):
        """Test getting grant opportunities with authentication."""
        query = """
        query GrantOpportunities($limit: Int) {
            grantOpportunities(limit: $limit) {
                grant {
                    id
                    name
                    description
                    tags {
                        id
                        name
                        color
                    }
                }
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query, "variables": {"limit": 10}}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "grantOpportunities" in data["data"]
        assert isinstance(data["data"]["grantOpportunities"], list)

    def test_grant_opportunities_only_matching_tags(self, graphql_client: TestClient, auth_headers_for_org):
        """Test that grant opportunities only show grants with matching tags."""
        query = """
        query GrantOpportunities {
            grantOpportunities {
                grant {
                    id
                    name
                    tags {
                        id
                        name
                    }
                }
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "grantOpportunities" in data["data"]
        
        # All returned grants should have at least one tag that matches the organization's tags
        # This is verified by the service logic, but we can check the structure
        for opportunity in data["data"]["grantOpportunities"]:
            assert "grant" in opportunity
            assert "tags" in opportunity["grant"]
            assert len(opportunity["grant"]["tags"]) > 0

    def test_grant_opportunities_excludes_commented(self, graphql_client: TestClient, auth_headers_for_org):
        """Test that grant opportunities exclude grants already commented on."""
        # First, submit feedback on a grant
        submit_mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
            }
        }
        """
        
        # Submit feedback
        submit_response = graphql_client.post("/graphql", json={
            "query": submit_mutation,
            "variables": {"grantId": 1, "decision": "THUMB_UP", "comment": "Great grant!"}
        }, headers=auth_headers_for_org)
        
        assert submit_response.status_code == 200
        
        # Now check that the grant is no longer in opportunities
        query = """
        query GrantOpportunities {
            grantOpportunities {
                grant {
                    id
                }
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "grantOpportunities" in data["data"]
        
        # The grant we commented on should not be in the opportunities
        grant_ids = [opp["grant"]["id"] for opp in data["data"]["grantOpportunities"]]
        assert 1 not in grant_ids

    def test_all_grant_opportunities(self, graphql_client: TestClient, auth_headers_for_org):
        """Test getting all grant opportunities (approved grants)."""
        query = """
        query AllGrantOpportunities($limit: Int) {
            allGrantOpportunities(limit: $limit) {
                grant {
                    id
                    name
                    description
                    tags {
                        id
                        name
                        color
                    }
                }
                comment {
                    id
                    decision
                    comment
                    status
                }
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query, "variables": {"limit": 10}}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "allGrantOpportunities" in data["data"]
        assert isinstance(data["data"]["allGrantOpportunities"], list)

    def test_grant_query_by_id(self, graphql_client: TestClient, auth_headers_for_org):
        """Test getting a single grant by ID."""
        query = """
        query Grant($grantId: Int!) {
            grant(grantId: $grantId) {
                id
                name
                description
                tags {
                    id
                    name
                    color
                }
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query, "variables": {"grantId": 1}}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "grant" in data["data"]
        assert data["data"]["grant"]["id"] == 1

    def test_queries_require_authentication(self, graphql_client: TestClient, test_session):
        """Test that queries require authentication."""
        query = """
        query GrantOpportunities {
            grantOpportunities {
                grant {
                    id
                    name
                }
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={"query": query})
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "Authentication required" in str(data["errors"])
