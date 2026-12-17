# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Types shared by the ORM models: enumerated values, translated texts and dates."""

from datetime import UTC, datetime
from typing import Literal, NotRequired, TypedDict

from sqlalchemy.dialects.postgresql import JSONB

type Availability = Literal["open_to_work", "internship", "apprenticeship", "not_available"]
"""What a member is looking for, shown as a badge on their portfolio."""

type ExperienceKind = Literal["work", "education", "training"]
"""Job (`work`), degree (`education`) or personal training (`training`)."""

type EmploymentStatus = Literal["employee", "supervisor", "executive"]
"""Status of a job: `supervisor` is an "agent de maîtrise", `executive` a "cadre"."""

type ContractType = Literal["permanent", "fixed_term", "apprenticeship", "internship", "temporary", "freelance"]
"""Contract of a job: `permanent` is a "CDI", `fixed_term` a "CDD"."""

type SkillCategory = Literal[
    "language",
    "framework",
    "database",
    "tool",
    "ai",
    "domain",
    "method",
    "design",
    "art",
    "soft_skill",
]
"""Group in which the website shows a skill."""

type SkillLevel = Literal["beginner", "intermediate", "advanced", "expert"]
"""Level computed by PostgreSQL from the score of a skill."""

type MimeType = Literal["image/webp", "application/pdf"]
"""Types of the stored files: the images are converted to WebP."""

type AttachmentKind = Literal["avatar", "cv_fr", "cv_en"]
"""Use of a file by a profile: profile picture, French CV or English CV."""

type MemberStatus = Literal["pending", "accepted"]
"""Answer of a member to the invitation to a project: `pending` until they accept."""


class L10n(TypedDict):
    """One text per locale. The website falls back to French when English is missing."""

    fr: str
    en: NotRequired[str]


# Without none_as_null, None would be stored as the JSON value `null`, which the l10n domain rejects.
L10N_COLUMN = JSONB(none_as_null=True)


def utc_now() -> datetime:
    """Return the current date and time.

    Returns:
        datetime: The current date and time, with the UTC time zone.
    """
    return datetime.now(UTC)
