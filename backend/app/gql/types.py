"""GraphQL types for the Grants Dashboard."""
import strawberry
from datetime import datetime


@strawberry.type
class Tag:
    id: int
    name: str
    description: str | None
    color: str


@strawberry.type
class Organization:
    id: int
    guid: str
    name: str
    description: str | None
    admin_username: str
    created_at: datetime
    updated_at: datetime


@strawberry.type
class Grant:
    id: int
    guid: str
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime
    tags: list[Tag]


@strawberry.type
class GrantComment:
    id: int
    guid: str
    organization_id: int
    grant_id: int
    decision: str
    comment: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    grant: Grant


@strawberry.type
class AuthPayload:
    """Response from login mutation."""
    token: str
    organization: Organization


@strawberry.type
class GrantOpportunity:
    """Grant opportunity shown in the card view."""
    grant: Grant
    # You can add more fields here like match_score, etc.


@strawberry.type
class GrantWithFeedback:
    """Grant with user's feedback shown in the table view."""
    grant: Grant
    comment: GrantComment

