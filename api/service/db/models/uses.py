# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `uses` association table."""

from sqlmodel import Field, SQLModel


class Uses(SQLModel, table=True):
    """Skill used by a project."""

    __tablename__ = "uses"

    project_id: int = Field(
        primary_key=True,
        foreign_key="projects.idproject",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idproject"},
    )
    skill_id: int = Field(
        primary_key=True,
        foreign_key="skills.idskill",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idskill"},
    )
