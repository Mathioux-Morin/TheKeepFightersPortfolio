# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Project schemas: project, members and gallery."""

from typing import Annotated, Self
lazy from datetime import date, datetime
lazy from uuid import UUID

from pydantic import AfterValidator, model_validator

from routers.schemas.base import L10nWrite, Position, ReadSchema, Slug, WebUrl, WriteSchema
lazy from routers.schemas.media import MediaRead
lazy from routers.schemas.skill import SkillRead
lazy from service.db.models.types import L10n, MemberStatus


class ProjectMemberRead(ReadSchema):
    """Member of a project, or pending invitation."""

    user_id: int
    status: MemberStatus
    role: L10n | None


def _keep_accepted(members: list[ProjectMemberRead]) -> list[ProjectMemberRead]:
    """Leave out the pending invitations.

    Args:
        members (list[ProjectMemberRead]): Every row of the project in `works_on`.

    Returns:
        list[ProjectMemberRead]: The members who accepted to appear on the project.
    """
    return [member for member in members if member.status == "accepted"]


class ProjectMemberWrite(WriteSchema):
    """Role of a member. The status only changes when the guest answers the invitation."""

    role: L10nWrite | None = None


class GalleryImageRead(ReadSchema):
    """Image of the gallery of a project."""

    media: MediaRead
    position: int


class GalleryImageWrite(WriteSchema):
    """Image added to the gallery of a project, or moved."""

    media_id: UUID
    position: Position = 0


class ProjectRead(ReadSchema):
    """Project with its cover, skills, members and gallery."""

    id: int
    slug: str
    title: L10n
    summary: L10n
    content: L10n | None
    cover: MediaRead | None
    repo_url: str | None
    demo_url: str | None
    started_on: date
    ended_on: date | None
    is_published: bool
    is_featured: bool
    position: int
    updated_at: datetime
    skills: list[SkillRead]
    # A guest who has not accepted yet is never shown on the project.
    members: Annotated[list[ProjectMemberRead], AfterValidator(_keep_accepted)]
    gallery: list[GalleryImageRead]


class ProjectWrite(WriteSchema):
    """Project entered by one of its members."""

    slug: Slug
    title: L10nWrite
    summary: L10nWrite
    content: L10nWrite | None = None
    cover_id: UUID | None = None
    repo_url: WebUrl | None = None
    demo_url: WebUrl | None = None
    started_on: date
    ended_on: date | None = None
    is_published: bool = False
    is_featured: bool = False
    position: Position = 0

    @model_validator(mode="after")
    def _check_dates(self) -> Self:
        """Apply the same rule as the CHECK constraint of the table.

        Returns:
            Self: The project, unchanged.

        Raises:
            ValueError: If the end date is before the start date.
        """
        if self.ended_on is not None and self.ended_on < self.started_on:
            msg = "ended_on must not be before started_on"
            raise ValueError(msg)
        return self
