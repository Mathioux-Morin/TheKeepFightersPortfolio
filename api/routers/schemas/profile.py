# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Profile schemas."""

from typing import Annotated
lazy from datetime import datetime

from pydantic import EmailStr, StringConstraints

from routers.schemas.base import L10nWrite, ReadSchema, Text, WriteSchema
lazy from service.db.models.types import Availability, L10n

type PhoneNumber = Annotated[str, StringConstraints(pattern=r"^\+[1-9][0-9]{6,14}$")]
"""Phone number in international format (E.164), e.g. `+33612345678`."""


class ProfileRead(ReadSchema):
    """Public profile.

    The contact details and the CVs are left out on purpose: the website only asks for them
    when the visitor clicks, so that spam bots cannot collect them from the page.
    """

    user_id: int
    slug: str
    is_public: bool
    display_name: str
    headline: L10n
    bio: L10n
    location: str | None
    contact_form_enabled: bool
    availability: Availability | None
    now: L10n | None
    now_updated_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ProfileContactRead(ReadSchema):
    """Contact details of a profile, returned on request only."""

    contact_email: str | None
    contact_phone: str | None


class ProfileWrite(WriteSchema):
    """Profile edited by its member. The slug is chosen with the account and never changes."""

    is_public: bool = False
    display_name: Text
    headline: L10nWrite
    bio: L10nWrite
    location: Text | None = None
    contact_email: EmailStr | None = None
    contact_phone: PhoneNumber | None = None
    contact_form_enabled: bool = True
    availability: Availability | None = None
    now: L10nWrite | None = None
