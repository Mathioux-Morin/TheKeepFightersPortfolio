# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `works_on` association table."""

from typing import TYPE_CHECKING

from sqlalchemy import Text
from sqlmodel import Field, Relationship, SQLModel

from service.db.models.types import L10N_COLUMN, L10n, MemberStatus

if TYPE_CHECKING:
    from service.db.models.project import Project
    from service.db.models.user import User


class WorksOn(SQLModel, table=True):
    """Author of a project, or pending invitation to become one."""

    __tablename__ = "works_on"

    project_id: int = Field(
        primary_key=True,
        foreign_key="projects.idproject",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idproject"},
    )
    user_id: int = Field(
        primary_key=True,
        foreign_key="users.iduser",
        ondelete="RESTRICT",
        sa_column_kwargs={"name": "iduser"},
    )
    status: MemberStatus = Field(default="pending", sa_type=Text)
    role: L10n | None = Field(default=None, sa_type=L10N_COLUMN)

    project: Project = Relationship(back_populates="members")
    user: User = Relationship(back_populates="memberships")
