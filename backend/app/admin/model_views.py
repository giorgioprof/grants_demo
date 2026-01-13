import logging

from sqladmin import ModelView
from sqladmin.filters import AllUniqueStringValuesFilter

from app.database import models

logger = logging.getLogger(__name__)


class TagsAdmin(ModelView, model=models.Tags):
    icon = "fa-solid fa-tags"
    name_plural = "Tags"

    column_list = [
        models.Tags.id,
        models.Tags.name,
        models.Tags.description,
        models.Tags.color,
    ]

    column_filters = [
        AllUniqueStringValuesFilter(models.Tags.name),
    ]


class OrganizationsAdmin(ModelView, model=models.Organizations):
    icon = "fa-solid fa-building"
    name_plural = "Organizations"

    column_list = [
        models.Organizations.id,
        models.Organizations.guid,
        models.Organizations.name,
        models.Organizations.description,
        models.Organizations.admin_username,
        models.Organizations.created_at,
        models.Organizations.updated_at,
    ]

    column_filters = [
        AllUniqueStringValuesFilter(models.Organizations.name),
        AllUniqueStringValuesFilter(models.Organizations.admin_username),
    ]

    column_formatters = {
        "created_at": lambda m, a: m.created_at.strftime("%b %d, %Y %H:%M UTC"),
        "updated_at": lambda m, a: m.updated_at.strftime("%b %d, %Y %H:%M UTC"),
    }


class GrantsAdmin(ModelView, model=models.Grants):
    icon = "fa-solid fa-graduation-cap"
    name_plural = "Grants"

    column_list = [
        models.Grants.id,
        models.Grants.guid,
        models.Grants.name,
        models.Grants.description,
        models.Grants.created_at,
        models.Grants.updated_at,
    ]

    column_filters = [
        AllUniqueStringValuesFilter(models.Grants.name),
    ]

    column_formatters = {
        "created_at": lambda m, a: m.created_at.strftime("%b %d, %Y %H:%M UTC"),
        "updated_at": lambda m, a: m.updated_at.strftime("%b %d, %Y %H:%M UTC"),
    }


class OrganizationsTagsAdmin(ModelView, model=models.OrganizationsTags):
    icon = "fa-solid fa-link"
    name_plural = "Organization Tags"

    column_list = [
        models.OrganizationsTags.organization_id,
        models.OrganizationsTags.tag_id,
    ]

    column_filters = [
        AllUniqueStringValuesFilter(models.OrganizationsTags.organization_id),
        AllUniqueStringValuesFilter(models.OrganizationsTags.tag_id),
    ]


class GrantsTagsAdmin(ModelView, model=models.GrantsTags):
    icon = "fa-solid fa-link"
    name_plural = "Grant Tags"

    column_list = [
        models.GrantsTags.grant_id,
        models.GrantsTags.tag_id,
    ]

    column_filters = [
        AllUniqueStringValuesFilter(models.GrantsTags.grant_id),
        AllUniqueStringValuesFilter(models.GrantsTags.tag_id),
    ]


class GrantCommentsAdmin(ModelView, model=models.GrantComments):
    icon = "fa-solid fa-comments"
    name_plural = "Grant Comments"

    column_list = [
        models.GrantComments.id,
        models.GrantComments.guid,
        models.GrantComments.organization_id,
        models.GrantComments.grant_id,
        models.GrantComments.decision,
        models.GrantComments.comment,
        models.GrantComments.created_at,
        models.GrantComments.updated_at,
    ]

    column_filters = [
        AllUniqueStringValuesFilter(models.GrantComments.decision),
        AllUniqueStringValuesFilter(models.GrantComments.organization_id),
        AllUniqueStringValuesFilter(models.GrantComments.grant_id),
    ]

    column_formatters = {
        "created_at": lambda m, a: m.created_at.strftime("%b %d, %Y %H:%M UTC"),
        "updated_at": lambda m, a: m.updated_at.strftime("%b %d, %Y %H:%M UTC"),
    }
