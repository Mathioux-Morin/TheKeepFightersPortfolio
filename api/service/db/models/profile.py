# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `profiles` table."""

from typing import TYPE_CHECKING
lazy from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, Relationship, SQLModel

from service.db.models.types import L10N_COLUMN, Availability, L10n, utc_now

if TYPE_CHECKING:
    from service.db.models.attaches import Attaches
    from service.db.models.user import User


class Profile(SQLModel, table=True):
    """Public profile of a user, one at most per user."""

    __tablename__ = "profiles"

    user_id: int = Field(
        primary_key=True,
        foreign_key="users.iduser",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "iduser"},
    )
    slug: str = Field(unique=True)
    is_public: bool = False
    display_name: str
    headline: L10n = Field(sa_type=L10N_COLUMN)
    bio: L10n = Field(sa_type=L10N_COLUMN)
    location: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    contact_form_enabled: bool = True
    availability: Availability | None = Field(default=None, sa_type=Text)
    now: L10n | None = Field(default=None, sa_type=L10N_COLUMN)
    now_updated_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now, sa_column_kwargs={"onupdate": utc_now})

    user: User = Relationship(back_populates="profile")
    attachments: list[Attaches] = Relationship(back_populates="profile", cascade_delete=True, passive_deletes=True)
