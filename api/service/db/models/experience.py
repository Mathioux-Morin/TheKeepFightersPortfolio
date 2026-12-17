# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `experiences` table."""

from typing import TYPE_CHECKING
lazy from datetime import date

from sqlalchemy import Text
from sqlmodel import Field, Relationship, SQLModel

from service.db.models.involves import Involves
from service.db.models.types import L10N_COLUMN, ContractType, EmploymentStatus, ExperienceKind, L10n

if TYPE_CHECKING:
    from service.db.models.experience_link import ExperienceLink
    from service.db.models.skill import Skill
    from service.db.models.user import User


class Experience(SQLModel, table=True):
    """Job, degree or personal training of a user."""

    __tablename__ = "experiences"

    id: int | None = Field(default=None, primary_key=True, sa_column_kwargs={"name": "idexperience"})
    user_id: int = Field(foreign_key="users.iduser", ondelete="CASCADE", sa_column_kwargs={"name": "iduser"})
    kind: ExperienceKind = Field(sa_type=Text)
    organization: str
    title: L10n = Field(sa_type=L10N_COLUMN)
    employment_status: EmploymentStatus | None = Field(default=None, sa_type=Text)
    contract_type: ContractType | None = Field(default=None, sa_type=Text)
    description: L10n = Field(sa_type=L10N_COLUMN)
    location: str | None = None
    start_on: date
    end_on: date | None = None

    user: User = Relationship(back_populates="experiences")
    links: list[ExperienceLink] = Relationship(
        back_populates="experience",
        cascade_delete=True,
        passive_deletes=True,
        sa_relationship_kwargs={"order_by": "ExperienceLink.position"},
    )
    skills: list[Skill] = Relationship(back_populates="experiences", link_model=Involves, passive_deletes=True)
