import random
from typing import Any

from faker import Faker
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.utilities import hash_password
from app.database import models
from app.database.database import async_session

fake = Faker()


async def get_fixtures() -> dict[str, list[dict[str, Any]]]:
    # Hash the password using utilities
    hashed_password = hash_password("pass")
    
    # Tags with different colors
    tags = [
        {"name": "Technology", "description": "Technology and innovation grants", "color": "#3498db"},
        {"name": "Science", "description": "Scientific research grants", "color": "#2ecc71"},
        {"name": "Art", "description": "Arts and culture grants", "color": "#e74c3c"},
        {"name": "Music", "description": "Music and performing arts grants", "color": "#9b59b6"},
        {"name": "Business", "description": "Business development grants", "color": "#f39c12"},
        {"name": "Education", "description": "Educational grants", "color": "#1abc9c"},
    ]
    
    # 4 organizations with random names and descriptions
    organizations = [
        {
            "name": fake.company(),
            "description": fake.catch_phrase(),
            "admin_username": "org1_admin",
            "admin_password": hashed_password,
        },
        {
            "name": fake.company(),
            "description": fake.catch_phrase(),
            "admin_username": "org2_admin",
            "admin_password": hashed_password,
        },
        {
            "name": fake.company(),
            "description": fake.catch_phrase(),
            "admin_username": "org3_admin",
            "admin_password": hashed_password,
        },
        {
            "name": fake.company(),
            "description": fake.catch_phrase(),
            "admin_username": "org4_admin",
            "admin_password": hashed_password,
        },
    ]
    
    # 10 grants with random data
    grants = [
        {
            "name": f"{fake.company()} {fake.bs().title()} Grant",
            "description": fake.paragraph(nb_sentences=3),
        }
        for _ in range(10)
    ]
    
    # Randomly assign 1-3 tags per organization
    organization_tags = []
    for org_idx in range(len(organizations)):
        num_tags = random.randint(1, 3)
        selected_tags = random.sample(range(len(tags)), num_tags)
        for tag_idx in selected_tags:
            organization_tags.append({
                "organization_id": org_idx + 1,  # IDs start at 1
                "tag_id": tag_idx + 1,
            })
    
    # Randomly assign 1-2 tags per grant
    grant_tags = []
    for grant_idx in range(len(grants)):
        num_tags = random.randint(1, 2)
        selected_tags = random.sample(range(len(tags)), num_tags)
        for tag_idx in selected_tags:
            grant_tags.append({
                "grant_id": grant_idx + 1,  # IDs start at 1
                "tag_id": tag_idx + 1,
            })

    return {
        "tags": tags,
        "organizations": organizations,
        "grants": grants,
        "organization_tags": organization_tags,
        "grant_tags": grant_tags,
    }


async def apply_fixtures() -> None:
    fixtures = await get_fixtures()
    async with async_session() as db:
        await _add_to_db(db, fixtures)


async def _add_to_db(
    db: AsyncSession, fixtures: dict[str, list[dict[str, Any]]]
) -> None:
    # Add tags first
    for tag in fixtures["tags"]:
        tag_obj = models.Tags(**tag)
        db.add(tag_obj)
    await db.commit()
    
    # Add organizations
    for organization in fixtures["organizations"]:
        organization_obj = models.Organizations(**organization)
        db.add(organization_obj)
    await db.commit()
    
    # Add grants
    for grant in fixtures["grants"]:
        grant_obj = models.Grants(**grant)
        db.add(grant_obj)
    await db.commit()
    
    # Add organization-tag associations
    for org_tag in fixtures["organization_tags"]:
        org_tag_obj = models.OrganizationsTags(**org_tag)
        db.add(org_tag_obj)
    await db.commit()
    
    # Add grant-tag associations
    for grant_tag in fixtures["grant_tags"]:
        grant_tag_obj = models.GrantsTags(**grant_tag)
        db.add(grant_tag_obj)
    await db.commit()
        

async def apply_test_fixtures(db: AsyncSession) -> None:
    fixtures = await get_fixtures()
    await _add_to_db(db, fixtures)
