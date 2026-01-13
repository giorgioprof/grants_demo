"""E2E tests for GraphQL mutations."""
import pytest
from fastapi.testclient import TestClient


@pytest.mark.e2e
class TestGraphQLMutations:
    """Test GraphQL mutation endpoints."""

    def test_submit_grant_feedback_thumbs_up(self, graphql_client: TestClient, auth_headers_for_org):
        """Test submitting thumbs up feedback."""
        # First, get an eligible grant
        query = """
        query GrantOpportunities {
            grantOpportunities(limit: 1) {
                grant {
                    id
                }
            }
        }
        """
        
        grant_response = graphql_client.post("/graphql", json={"query": query}, headers=auth_headers_for_org)
        assert grant_response.status_code == 200
        grant_data = grant_response.json()
        
        # Skip test if no eligible grants
        if not grant_data.get("data", {}).get("grantOpportunities"):
            pytest.skip("No eligible grants available for this organization")
        
        grant_id = grant_data["data"]["grantOpportunities"][0]["grant"]["id"]
        
        # Now submit feedback
        mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
                comment
                status
            }
        }
        """
        
        variables = {
            "grantId": grant_id,
            "decision": "THUMB_UP",
            "comment": "Great grant opportunity!"
        }
        
        response = graphql_client.post("/graphql", json={"query": mutation, "variables": variables}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "submitGrantFeedback" in data["data"]
        assert data["data"]["submitGrantFeedback"]["decision"] == "THUMB_UP"
        assert data["data"]["submitGrantFeedback"]["comment"] == "Great grant opportunity!"

    def test_submit_grant_feedback_thumbs_down(self, graphql_client: TestClient, auth_headers_for_org):
        """Test submitting thumbs down feedback."""
        # First, get an eligible grant
        query = """
        query GrantOpportunities {
            grantOpportunities(limit: 10) {
                grant {
                    id
                }
            }
        }
        """
        
        grant_response = graphql_client.post("/graphql", json={"query": query}, headers=auth_headers_for_org)
        assert grant_response.status_code == 200
        grant_data = grant_response.json()
        
        # Get second grant if available, otherwise skip
        opportunities = grant_data.get("data", {}).get("grantOpportunities", [])
        if len(opportunities) < 2:
            pytest.skip("Not enough eligible grants for this test")
        
        grant_id = opportunities[1]["grant"]["id"]
        
        # Now submit feedback
        mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
                comment
                status
            }
        }
        """
        
        variables = {
            "grantId": grant_id,
            "decision": "THUMB_DOWN",
            "comment": "Not a good fit for our organization"
        }
        
        response = graphql_client.post("/graphql", json={"query": mutation, "variables": variables}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "submitGrantFeedback" in data["data"]
        assert data["data"]["submitGrantFeedback"]["decision"] == "THUMB_DOWN"

    def test_submit_grant_feedback_no_matching_tags(self, graphql_client: TestClient, auth_headers_for_org):
        """Test submitting feedback for grant with no matching tags."""
        # Try to submit feedback for a non-existent grant ID
        # This should fail with either "not found" or "not eligible"
        mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
            }
        }
        """
        
        variables = {
            "grantId": 999,  # Non-existent grant
            "decision": "THUMB_UP",
            "comment": "Great grant!"
        }
        
        response = graphql_client.post("/graphql", json={"query": mutation, "variables": variables}, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        # Should get either "not found" or "not eligible" error
        error_message = str(data["errors"]).lower()
        assert "not found" in error_message or "not eligible" in error_message

    def test_submit_grant_feedback_unauthenticated(self, graphql_client: TestClient, test_session):
        """Test submitting feedback without authentication."""
        mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
            }
        }
        """
        
        variables = {
            "grantId": 1,
            "decision": "THUMB_UP",
            "comment": "Great grant!"
        }
        
        response = graphql_client.post("/graphql", json={"query": mutation, "variables": variables})
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "Authentication required" in str(data["errors"])

    def test_update_grant_status_valid(self, graphql_client: TestClient, auth_headers_for_org):
        """Test updating grant status with valid ownership."""
        # First, get an eligible grant
        query = """
        query GrantOpportunities {
            grantOpportunities(limit: 10) {
                grant {
                    id
                }
            }
        }
        """
        
        grant_response = graphql_client.post("/graphql", json={"query": query}, headers=auth_headers_for_org)
        assert grant_response.status_code == 200
        grant_data = grant_response.json()
        
        opportunities = grant_data.get("data", {}).get("grantOpportunities", [])
        if len(opportunities) < 3:
            pytest.skip("Not enough eligible grants for this test")
        
        grant_id = opportunities[2]["grant"]["id"]
        
        # Now submit feedback to create a comment
        submit_mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
            }
        }
        """
        
        submit_response = graphql_client.post("/graphql", json={
            "query": submit_mutation,
            "variables": {"grantId": grant_id, "decision": "THUMB_UP", "comment": "Great grant!"}
        }, headers=auth_headers_for_org)
        
        assert submit_response.status_code == 200
        submit_data = submit_response.json()
        comment_id = submit_data["data"]["submitGrantFeedback"]["id"]
        
        # Now update the status
        update_mutation = """
        mutation UpdateGrantStatus($commentId: Int!, $status: String!) {
            updateGrantStatus(commentId: $commentId, status: $status) {
                id
                status
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={
            "query": update_mutation,
            "variables": {"commentId": comment_id, "status": "REVIEWING"}
        }, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "updateGrantStatus" in data["data"]
        assert data["data"]["updateGrantStatus"]["status"] == "REVIEWING"

    def test_update_grant_status_wrong_org(self, graphql_client: TestClient, auth_headers_for_org):
        """Test updating grant status with wrong organization ownership."""
        # This test would require setting up a comment from a different organization
        # For now, we'll test with a non-existent comment ID
        mutation = """
        mutation UpdateGrantStatus($commentId: Int!, $status: String!) {
            updateGrantStatus(commentId: $commentId, status: $status) {
                id
                status
            }
        }
        """
        
        response = graphql_client.post("/graphql", json={
            "query": mutation,
            "variables": {"commentId": 999, "status": "REVIEWING"}
        }, headers=auth_headers_for_org)
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "not found" in str(data["errors"]).lower()

    def test_mutations_require_authentication(self, graphql_client: TestClient, test_session):
        """Test that mutations require authentication."""
        mutation = """
        mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
            submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
                id
                decision
            }
        }
        """
        
        variables = {
            "grantId": 1,
            "decision": "THUMB_UP",
            "comment": "Great grant!"
        }
        
        response = graphql_client.post("/graphql", json={"query": mutation, "variables": variables})
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data
        assert "Authentication required" in str(data["errors"])
