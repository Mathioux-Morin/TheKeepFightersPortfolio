# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Media schemas."""

lazy from datetime import datetime
lazy from uuid import UUID

from routers.schemas.base import L10nWrite, ReadSchema, WriteSchema
lazy from service.db.models.types import AttachmentKind, L10n, MimeType


class MediaRead(ReadSchema):
    """Uploaded file. Its storage key stays internal to the API."""

    id: UUID
    mime_type: MimeType
    width: int | None
    height: int | None
    size_bytes: int
    alt: L10n
    created_at: datetime


class MediaWrite(WriteSchema):
    """Only editable field of a file: the others are read from the file when it is uploaded."""

    alt: L10nWrite


class AttachmentRead(ReadSchema):
    """Profile picture or CV of a profile."""

    kind: AttachmentKind
    media: MediaRead


class AttachmentWrite(WriteSchema):
    """Profile picture or CV chosen by a member among the uploaded files."""

    kind: AttachmentKind
    media_id: UUID
