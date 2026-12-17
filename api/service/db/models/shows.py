# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `shows` association table."""

from typing import TYPE_CHECKING
lazy from uuid import UUID

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from service.db.models.media import Media
    from service.db.models.project import Project


class Shows(SQLModel, table=True):
    """Image of the gallery of a project."""

    __tablename__ = "shows"

    project_id: int = Field(
        primary_key=True,
        foreign_key="projects.idproject",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idproject"},
    )
    media_id: UUID = Field(
        primary_key=True,
        foreign_key="media.idmedia",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idmedia"},
    )
    position: int = 0

    project: Project = Relationship(back_populates="gallery")
    media: Media = Relationship()
