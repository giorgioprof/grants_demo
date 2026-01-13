export interface Tag {
  id: number;
  name: string;
  description: string | null;
  color: string;
}

export interface Grant {
  id: number;
  guid: string;
  name: string;
  description: string | null;
  createdAt: string;
  updatedAt: string;
  tags: Tag[];
}

export interface GrantComment {
  id: number;
  guid: string;
  organizationId: number;
  grantId: number;
  decision: string;
  comment: string | null;
  status: string;
  createdAt: string;
  updatedAt: string;
  grant: Grant;
}

export interface Organization {
  id: number;
  guid: string;
  name: string;
  description: string | null;
  adminUsername: string;
  createdAt: string;
  updatedAt: string;
}

export interface GrantOpportunity {
  grant: Grant;
}

export interface GrantWithFeedback {
  grant: Grant;
  comment: GrantComment;
}

export interface AuthPayload {
  token: string;
  organization: Organization;
}

