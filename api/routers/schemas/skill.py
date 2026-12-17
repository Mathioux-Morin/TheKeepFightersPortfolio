# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Skill schemas: shared catalog and skills mastered by a member."""

from typing import Annotated

from pydantic import Field

from routers.schemas.base import L10nWrite, Position, ReadSchema, Text, WriteSchema
lazy from service.db.models.types import L10n, SkillCategory, SkillLevel


class SkillRead(ReadSchema):
    """Skill of the catalog."""

    id: int
    name: L10n
    category: SkillCategory
    icon: str | None


class SkillWrite(WriteSchema):
    """Skill added to the catalog, or corrected."""

    name: L10nWrite
    category: SkillCategory
    icon: Text | None = None


class MasteredSkillRead(ReadSchema):
    """Skill of a member, with the level computed by PostgreSQL from the score."""

    skill: SkillRead
    score: int
    level: SkillLevel
    position: int


class MasteredSkillWrite(WriteSchema):
    """Score of a member for a skill. The level cannot be written."""

    skill_id: int
    score: Annotated[int, Field(ge=0, le=100)]
    position: Position = 0
