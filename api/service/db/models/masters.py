# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `masters` association table."""

from typing import TYPE_CHECKING

from sqlalchemy import FetchedValue, SmallInteger, Text
from sqlmodel import Field, Relationship, SQLModel

lazy from service.db.models.types import SkillLevel

if TYPE_CHECKING:
    from service.db.models.skill import Skill
    from service.db.models.user import User


class Masters(SQLModel, table=True):
    """Skill mastered by a user, with a self-assessed score."""

    __tablename__ = "masters"

    user_id: int = Field(
        primary_key=True,
        foreign_key="users.iduser",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "iduser"},
    )
    skill_id: int = Field(
        primary_key=True,
        foreign_key="skills.idskill",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idskill"},
    )
    score: int = Field(sa_type=SmallInteger)
    # Computed by PostgreSQL from the score, read only: None until the row is saved.
    level: SkillLevel | None = Field(
        default=None,
        nullable=False,
        sa_type=Text,
        sa_column_kwargs={"server_default": FetchedValue(), "server_onupdate": FetchedValue()},
    )
    position: int = 0

    user: User = Relationship(back_populates="skills")
    skill: Skill = Relationship()
