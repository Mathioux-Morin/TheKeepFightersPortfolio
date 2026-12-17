# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `attaches` association table."""

from typing import TYPE_CHECKING
lazy from uuid import UUID

from sqlalchemy import Text
from sqlmodel import Field, Relationship, SQLModel

lazy from service.db.models.types import AttachmentKind

if TYPE_CHECKING:
    from service.db.models.media import Media
    from service.db.models.profile import Profile


class Attaches(SQLModel, table=True):
    """Profile picture or CV of a profile, one file at most per kind."""

    __tablename__ = "attaches"

    user_id: int = Field(
        primary_key=True,
        foreign_key="profiles.iduser",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "iduser"},
    )
    media_id: UUID = Field(
        primary_key=True,
        foreign_key="media.idmedia",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idmedia"},
    )
    kind: AttachmentKind = Field(sa_type=Text)

    profile: Profile = Relationship(back_populates="attachments")
    media: Media = Relationship()
