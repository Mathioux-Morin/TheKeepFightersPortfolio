# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Tests of the validation rules of the write schemas."""

import pytest
from pydantic import BaseModel, ValidationError

from routers.schemas import (
    ExperienceLinkWrite,
    ExperienceWrite,
    MasteredSkillWrite,
    ProfileWrite,
    ProjectWrite,
    SocialLinkWrite,
)

TEXT = {"fr": "Texte"}
PROFILE = {"display_name": "Panda", "headline": TEXT, "bio": TEXT}
EXPERIENCE = {
    "kind": "work",
    "organization": "ACME",
    "title": TEXT,
    "description": TEXT,
    "start_on": "2026-01-01",
}
PROJECT = {"slug": "my-project", "title": TEXT, "summary": TEXT, "started_on": "2026-01-01"}
LINK = {"kind": "website", "url": "https://example.com"}


@pytest.mark.parametrize(
    ("schema", "data"),
    [
        pytest.param(ProfileWrite, PROFILE, id="minimal-profile"),
        pytest.param(ProfileWrite, PROFILE | {"contact_phone": "+33612345678"}, id="phone"),
        pytest.param(ProfileWrite, PROFILE | {"now": {"fr": "Texte", "en": "Text"}}, id="two-locales"),
        pytest.param(ExperienceWrite, EXPERIENCE | {"contract_type": "permanent"}, id="contract-on-work"),
        pytest.param(ExperienceWrite, EXPERIENCE | {"end_on": "2026-01-01"}, id="one-day-experience"),
        pytest.param(ProjectWrite, PROJECT, id="minimal-project"),
        pytest.param(ExperienceLinkWrite, LINK | {"kind": "certificate"}, id="certificate-on-experience"),
        pytest.param(MasteredSkillWrite, {"skill_id": 1, "score": 100}, id="highest-score"),
    ],
)
def test_valid_data_is_accepted(schema: type[BaseModel], data: dict[str, object]) -> None:
    """Data allowed by the database is accepted."""
    schema.model_validate(data)


@pytest.mark.parametrize(
    ("schema", "data"),
    [
        pytest.param(ProfileWrite, PROFILE | {"bio": {"en": "Text"}}, id="french-missing"),
        pytest.param(ProfileWrite, PROFILE | {"bio": {"fr": "  "}}, id="french-blank"),
        pytest.param(ProfileWrite, PROFILE | {"bio": {"fr": "Texte", "de": "Text"}}, id="unknown-locale"),
        pytest.param(ProfileWrite, PROFILE | {"contact_phone": "0612345678"}, id="national-phone"),
        pytest.param(ProfileWrite, PROFILE | {"contact_email": "panda"}, id="invalid-email"),
        pytest.param(ProfileWrite, PROFILE | {"slug": "other"}, id="slug-not-editable"),
        pytest.param(ExperienceWrite, EXPERIENCE | {"end_on": "2025-12-31"}, id="experience-dates"),
        pytest.param(
            ExperienceWrite,
            EXPERIENCE | {"kind": "education", "contract_type": "internship"},
            id="contract-on-education",
        ),
        pytest.param(ProjectWrite, PROJECT | {"slug": "My Project"}, id="invalid-slug"),
        pytest.param(ProjectWrite, PROJECT | {"ended_on": "2025-12-31"}, id="project-dates"),
        pytest.param(ProjectWrite, PROJECT | {"repo_url": "javascript:alert(1)"}, id="unsafe-url"),
        pytest.param(SocialLinkWrite, LINK | {"kind": "certificate"}, id="certificate-on-member"),
        pytest.param(MasteredSkillWrite, {"skill_id": 1, "score": 101}, id="score-too-high"),
        pytest.param(MasteredSkillWrite, {"skill_id": 1, "score": 50, "level": "expert"}, id="level-not-writable"),
    ],
)
def test_invalid_data_is_rejected(schema: type[BaseModel], data: dict[str, object]) -> None:
    """Data rejected by the database or by the specifications is refused."""
    with pytest.raises(ValidationError):
        schema.model_validate(data)


def test_url_is_kept_as_typed() -> None:
    """The URL is checked but not rewritten."""
    assert SocialLinkWrite.model_validate(LINK).url == "https://example.com"
