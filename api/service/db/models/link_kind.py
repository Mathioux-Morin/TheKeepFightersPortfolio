# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `link_kinds` table."""

from sqlmodel import Field, SQLModel


class LinkKind(SQLModel, table=True):
    """Kind of link (network, website, certificate), with its icon and URL pattern."""

    __tablename__ = "link_kinds"

    kind: str = Field(primary_key=True)
    url_pattern: str  # PostgreSQL regular expression the URL must match
    icon: str
