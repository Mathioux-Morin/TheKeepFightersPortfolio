# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `involves` association table."""

from sqlmodel import Field, SQLModel


class Involves(SQLModel, table=True):
    """Skill used during a job, or learned during a degree or a training."""

    __tablename__ = "involves"

    experience_id: int = Field(
        primary_key=True,
        foreign_key="experiences.idexperience",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idexperience"},
    )
    skill_id: int = Field(
        primary_key=True,
        foreign_key="skills.idskill",
        ondelete="CASCADE",
        sa_column_kwargs={"name": "idskill"},
    )
