# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Link schemas: link kinds, links of a member and links of an experience."""

from typing import Annotated

from pydantic import AfterValidator

from routers.schemas.base import Position, ReadSchema, Text, WebUrl, WriteSchema


def _reject_certificate(kind: str) -> str:
    """Refuse the `certificate` kind, like the CHECK constraint of `social_links`.

    Args:
        kind (str): The link kind entered.

    Returns:
        str: The same kind, unchanged.

    Raises:
        ValueError: If the kind is `certificate`.
    """
    if kind == "certificate":
        msg = "certificate is reserved to the experiences"
        raise ValueError(msg)
    return kind


class LinkKindRead(ReadSchema):
    """Kind of link, with the icon to show and the pattern its URLs must match."""

    kind: str
    url_pattern: str
    icon: str


class LinkRead(ReadSchema):
    """Link of a member or of an experience."""

    id: int
    kind: str
    url: str
    label: str | None
    position: int


class ExperienceLinkWrite(WriteSchema):
    """Link of an experience. The URL pattern of the kind is in the database: the route checks it."""

    kind: Text
    url: WebUrl
    label: Text | None = None
    position: Position = 0


class SocialLinkWrite(ExperienceLinkWrite):
    """Link of a member, of any kind except `certificate`."""

    kind: Annotated[Text, AfterValidator(_reject_certificate)]
