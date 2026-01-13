import { GraphQLClient, gql } from 'graphql-request';
import type { AuthPayload, GrantOpportunity, GrantWithFeedback, Organization, GrantComment } from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8081/graphql';

export const createGraphQLClient = (token?: string | null) => {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  return new GraphQLClient(API_URL, { headers });
};

// Queries
export const GRANT_OPPORTUNITIES_QUERY = gql`
  query GrantOpportunities($limit: Int) {
    grantOpportunities(limit: $limit) {
      grant {
        id
        guid
        name
        description
        createdAt
        updatedAt
        tags {
          id
          name
          description
          color
        }
      }
    }
  }
`;

export const ALL_GRANT_OPPORTUNITIES_QUERY = gql`
  query AllGrantOpportunities($limit: Int) {
    allGrantOpportunities(limit: $limit) {
      grant {
        id
        guid
        name
        description
        tags {
          id
          name
          description
          color
        }
      }
      comment {
        id
        guid
        organizationId
        grantId
        decision
        comment
        status
        createdAt
        updatedAt
      }
    }
  }
`;

export const ME_QUERY = gql`
  query Me {
    me {
      id
      guid
      name
      description
      adminUsername
      createdAt
      updatedAt
    }
  }
`;

export const SEARCH_GRANT_OPPORTUNITIES_QUERY = gql`
  query SearchGrantOpportunities($searchTerm: String!, $limit: Int) {
    searchGrantOpportunities(searchTerm: $searchTerm, limit: $limit) {
      grant {
        id
        guid
        name
        description
        createdAt
        updatedAt
        tags {
          id
          name
          description
          color
        }
      }
    }
  }
`;

export const DASHBOARD_DATA_QUERY = gql`
  query DashboardData($opportunitiesLimit: Int, $approvedLimit: Int) {
    grantOpportunities(limit: $opportunitiesLimit) {
      grant {
        id
        guid
        name
        description
        createdAt
        updatedAt
        tags {
          id
          name
          description
          color
        }
      }
    }
    allGrantOpportunities(limit: $approvedLimit) {
      grant {
        id
        guid
        name
        description
        tags {
          id
          name
          description
          color
        }
      }
      comment {
        id
        guid
        organizationId
        grantId
        decision
        comment
        status
        createdAt
        updatedAt
      }
    }
  }
`;

// Mutations
export const LOGIN_MUTATION = gql`
  mutation Login($username: String!, $password: String!) {
    login(username: $username, password: $password) {
      token
      organization {
        id
        guid
        name
        description
        adminUsername
        createdAt
        updatedAt
      }
    }
  }
`;

export const SUBMIT_GRANT_FEEDBACK_MUTATION = gql`
  mutation SubmitGrantFeedback($grantId: Int!, $decision: String!, $comment: String) {
    submitGrantFeedback(grantId: $grantId, decision: $decision, comment: $comment) {
      id
      guid
      decision
      comment
      status
      createdAt
    }
  }
`;

export const UPDATE_GRANT_STATUS_MUTATION = gql`
  mutation UpdateGrantStatus($commentId: Int!, $status: String!) {
    updateGrantStatus(commentId: $commentId, status: $status) {
      id
      guid
      status
      updatedAt
    }
  }
`;

// API Functions
export const loginMutation = async (username: string, password: string): Promise<AuthPayload> => {
  const client = createGraphQLClient();
  const data = await client.request<{ login: AuthPayload }>(LOGIN_MUTATION, { username, password });
  return data.login;
};

export const getMeQuery = async (token: string): Promise<Organization> => {
  const client = createGraphQLClient(token);
  const data = await client.request<{ me: Organization }>(ME_QUERY);
  return data.me;
};

export const getGrantOpportunities = async (token: string, limit = 20): Promise<GrantOpportunity[]> => {
  const client = createGraphQLClient(token);
  const data = await client.request<{ grantOpportunities: GrantOpportunity[] }>(
    GRANT_OPPORTUNITIES_QUERY,
    { limit }
  );
  return data.grantOpportunities;
};

export const searchGrantOpportunities = async (
  token: string,
  searchTerm: string,
  limit = 20
): Promise<GrantOpportunity[]> => {
  const client = createGraphQLClient(token);
  const data = await client.request<{ searchGrantOpportunities: GrantOpportunity[] }>(
    SEARCH_GRANT_OPPORTUNITIES_QUERY,
    { searchTerm, limit }
  );
  return data.searchGrantOpportunities;
};

export const getAllGrantOpportunities = async (token: string, limit = 50): Promise<GrantWithFeedback[]> => {
  const client = createGraphQLClient(token);
  const data = await client.request<{ allGrantOpportunities: GrantWithFeedback[] }>(
    ALL_GRANT_OPPORTUNITIES_QUERY,
    { limit }
  );
  return data.allGrantOpportunities;
};

export const submitGrantFeedback = async (
  token: string,
  grantId: number,
  decision: string,
  comment: string
): Promise<GrantComment> => {
  const client = createGraphQLClient(token);
  const data = await client.request<{ submitGrantFeedback: GrantComment }>(
    SUBMIT_GRANT_FEEDBACK_MUTATION,
    { grantId, decision, comment }
  );
  return data.submitGrantFeedback;
};

export const updateGrantStatus = async (
  token: string,
  commentId: number,
  status: string
): Promise<GrantComment> => {
  const client = createGraphQLClient(token);
  const data = await client.request<{ updateGrantStatus: GrantComment }>(
    UPDATE_GRANT_STATUS_MUTATION,
    { commentId, status }
  );
  return data.updateGrantStatus;
};

export interface DashboardData {
  grantOpportunities: GrantOpportunity[];
  allGrantOpportunities: GrantWithFeedback[];
}

export const getDashboardData = async (
  token: string,
  opportunitiesLimit = 20,
  approvedLimit = 50
): Promise<DashboardData> => {
  const client = createGraphQLClient(token);
  const data = await client.request<DashboardData>(
    DASHBOARD_DATA_QUERY,
    { opportunitiesLimit, approvedLimit }
  );
  return data;
};

