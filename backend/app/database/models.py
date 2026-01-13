import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import TIMESTAMP, Column, func
from sqlmodel import Field, Relationship, SQLModel


class Decision(StrEnum):
    """Decision for grant feedback."""
    THUMB_UP = "THUMB_UP"
    THUMB_DOWN = "THUMB_DOWN"


class GrantStatus(StrEnum):
    """Status for grant application tracking."""
    APPLIED = "APPLIED"
    REVIEWING = "REVIEWING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class Tags(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(nullable=False, index=True, max_length=255)
    description: str | None = Field(default=None)    
    color: str = Field(nullable=False, max_length=7, default="#000000")
    
    # Relationships
    organizations: list["OrganizationsTags"] = Relationship(back_populates="tag")
    grants: list["GrantsTags"] = Relationship(back_populates="tag")


class Organizations(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    guid: str = Field(max_length=36, unique=True, default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(nullable=False, index=True, max_length=255)
    description: str | None = Field(default=None)
    admin_username: str = Field(nullable=False, max_length=64)
    admin_password: str = Field(nullable=False)
    created_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False,
        )
    )
    
    # Relationships
    tags: list["OrganizationsTags"] = Relationship(back_populates="organization")
    comments: list["GrantComments"] = Relationship(back_populates="organization")


class OrganizationsTags(SQLModel, table=True):
    organization_id: int = Field(foreign_key="organizations.id", primary_key=True)
    organization: Organizations = Relationship(back_populates="tags")
    tag_id: int = Field(foreign_key="tags.id", primary_key=True)
    tag: Tags = Relationship(back_populates="organizations")


class Grants(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    guid: str = Field(max_length=36, unique=True, default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(nullable=False, index=True, max_length=255)
    description: str | None = Field(default=None)
    created_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False,
        )
    )
    
    # Relationships
    tags: list["GrantsTags"] = Relationship(back_populates="grant")
    comments: list["GrantComments"] = Relationship(back_populates="grant")

class GrantsTags(SQLModel, table=True):
    grant_id: int = Field(foreign_key="grants.id", primary_key=True)
    grant: Grants = Relationship(back_populates="tags")
    tag_id: int = Field(foreign_key="tags.id", primary_key=True)
    tag: Tags = Relationship(back_populates="grants")


class GrantComments(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    guid: str = Field(max_length=36, unique=True, index=True, default_factory=lambda: str(uuid.uuid4()))
    organization_id: int = Field(foreign_key="organizations.id", index=True)
    organization: Organizations = Relationship(back_populates="comments")
    grant_id: int = Field(foreign_key="grants.id", index=True)
    grant: Grants = Relationship(back_populates="comments")
    decision: Decision = Field(default=Decision.THUMB_UP)
    comment: str | None = Field(default=None)
    status: GrantStatus = Field(default=GrantStatus.APPLIED)
    created_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False,
        )
    )