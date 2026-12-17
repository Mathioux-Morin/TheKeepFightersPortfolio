# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `skills` table."""

from typing import TYPE_CHECKING

from sqlalchemy import Text
from sqlmodel import Field, Relationship, SQLModel

from service.db.models.involves import Involves
from service.db.models.types import L10N_COLUMN, L10n, SkillCategory
from service.db.models.uses import Uses

if TYPE_CHECKING:
    from service.db.models.experience import Experience
    from service.db.models.project import Project


class Skill(SQLModel, table=True):
    """Skill of the catalog shared by the profiles, experiences and projects."""

    __tablename__ = "skills"

    id: int | None = Field(default=None, primary_key=True, sa_column_kwargs={"name": "idskill"})
    name: L10n = Field(sa_type=L10N_COLUMN)
    category: SkillCategory = Field(sa_type=Text)
    icon: str | None = None

    experiences: list[Experience] = Relationship(
        back_populates="skills",
        link_model=Involves,
        passive_deletes=True,
    )
    projects: list[Project] = Relationship(back_populates="skills", link_model=Uses, passive_deletes=True)
