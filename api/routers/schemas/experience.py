# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Experience schemas."""

from typing import Self
lazy from datetime import date

from pydantic import model_validator

from routers.schemas.base import L10nWrite, ReadSchema, Text, WriteSchema
lazy from routers.schemas.link import LinkRead
lazy from routers.schemas.skill import SkillRead
lazy from service.db.models.types import ContractType, EmploymentStatus, ExperienceKind, L10n


class ExperienceRead(ReadSchema):
    """Job, degree or training of a member, with its links and skills."""

    id: int
    user_id: int
    kind: ExperienceKind
    organization: str
    title: L10n
    employment_status: EmploymentStatus | None
    contract_type: ContractType | None
    description: L10n
    location: str | None
    start_on: date
    end_on: date | None
    links: list[LinkRead]
    skills: list[SkillRead]


class ExperienceWrite(WriteSchema):
    """Job, degree or training entered by a member."""

    kind: ExperienceKind
    organization: Text
    title: L10nWrite
    employment_status: EmploymentStatus | None = None
    contract_type: ContractType | None = None
    description: L10nWrite
    location: Text | None = None
    start_on: date
    end_on: date | None = None

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        """Apply the same rules as the CHECK constraints of the table.

        Returns:
            Self: The experience, unchanged.

        Raises:
            ValueError: If the end date is before the start date, or if an employment status or
                contract type is given for anything other than `work`.
        """
        if self.end_on is not None and self.end_on < self.start_on:
            msg = "end_on must not be before start_on"
            raise ValueError(msg)
        if self.kind != "work" and (self.employment_status is not None or self.contract_type is not None):
            msg = "employment_status and contract_type only apply to work"
            raise ValueError(msg)
        return self
