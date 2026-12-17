# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `projects` table."""

from typing import TYPE_CHECKING, Optional
lazy from datetime import date, datetime
lazy from uuid import UUID

from sqlmodel import Field, Relationship, SQLModel

from service.db.models.types import L10N_COLUMN, L10n, utc_now
from service.db.models.uses import Uses

if TYPE_CHECKING:
    from service.db.models.media import Media
    from service.db.models.shows import Shows
    from service.db.models.skill import Skill
    from service.db.models.works_on import WorksOn


class Project(SQLModel, table=True):
    """Project shown on the portfolio. Always keeps at least one accepted member."""

    __tablename__ = "projects"

    id: int | None = Field(default=None, primary_key=True, sa_column_kwargs={"name": "idproject"})
    slug: str = Field(unique=True)
    title: L10n = Field(sa_type=L10N_COLUMN)
    summary: L10n = Field(sa_type=L10N_COLUMN)
    content: L10n | None = Field(default=None, sa_type=L10N_COLUMN)
    cover_id: UUID | None = Field(
        default=None,
        unique=True,
        foreign_key="media.idmedia",
        ondelete="SET NULL",
        sa_column_kwargs={"name": "idcover"},
    )
    repo_url: str | None = None
    demo_url: str | None = None
    started_on: date
    ended_on: date | None = None
    is_published: bool = False
    is_featured: bool = False
    position: int = 0
    updated_at: datetime = Field(default_factory=utc_now, sa_column_kwargs={"onupdate": utc_now})

    # Optional["..."]: SQLModel cannot resolve `Media | None` when Media is not imported.
    cover: Optional["Media"] = Relationship()  # noqa: UP037, UP045
    # Pending invitations included: filter on the status before showing the members.
    members: list[WorksOn] = Relationship(back_populates="project", cascade_delete=True, passive_deletes=True)
    skills: list[Skill] = Relationship(back_populates="projects", link_model=Uses, passive_deletes=True)
    gallery: list[Shows] = Relationship(
        back_populates="project",
        cascade_delete=True,
        passive_deletes=True,
        sa_relationship_kwargs={"order_by": "Shows.position"},
    )
