# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM model of the `social_links` table."""

from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from service.db.models.link_kind import LinkKind
    from service.db.models.user import User


class SocialLink(SQLModel, table=True):
    """External link of a user, shown on their portfolio."""

    __tablename__ = "social_links"

    id: int | None = Field(default=None, primary_key=True, sa_column_kwargs={"name": "idsociallink"})
    user_id: int = Field(foreign_key="users.iduser", ondelete="CASCADE", sa_column_kwargs={"name": "iduser"})
    kind: str = Field(foreign_key="link_kinds.kind", ondelete="RESTRICT")
    url: str
    label: str | None = None
    position: int = 0

    user: User = Relationship(back_populates="social_links")
    link_kind: LinkKind = Relationship()
