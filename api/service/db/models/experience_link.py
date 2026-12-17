# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `experience_links` table."""

from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from service.db.models.experience import Experience
    from service.db.models.link_kind import LinkKind


class ExperienceLink(SQLModel, table=True):
    """Link of an experience, e.g. the website of a company or a certificate."""

    __tablename__ = "experience_links"

    id: int | None = Field(default=None, primary_key=True, sa_column_kwargs={"name": "idexperiencelink"})
    experience_id: int = Field(
        foreign_key="experiences.idexperience",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idexperience"},
    )
    kind: str = Field(foreign_key="link_kinds.kind", ondelete="RESTRICT")
    url: str
    label: str | None = None
    position: int = 0

    experience: Experience = Relationship(back_populates="links")
    link_kind: LinkKind = Relationship()
