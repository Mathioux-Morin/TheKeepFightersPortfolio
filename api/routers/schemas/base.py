# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Base classes and types shared by the read and write schemas."""

from typing import Annotated, NotRequired, TypedDict

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, HttpUrl, StringConstraints, TypeAdapter, with_config

_http_url = TypeAdapter(HttpUrl)


def _check_url(value: str) -> str:
    """Check that a text is an HTTP or HTTPS URL, without rewriting it.

    Args:
        value (str): The URL entered.

    Returns:
        str: The same URL, unchanged.

    Raises:
        ValidationError: If the text is not a valid HTTP or HTTPS URL.
    """
    _http_url.validate_python(value)
    return value


type Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
"""Text that cannot be blank. The spaces around it are removed."""

type Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
"""URL identifier: lowercase letters and digits, separated by single hyphens."""

type WebUrl = Annotated[str, AfterValidator(_check_url)]
"""URL checked but kept as typed: HttpUrl would rewrite it (trailing slash, punycode)."""

type Position = Annotated[int, Field(ge=0, le=2**31 - 1)]
"""Display order, from 0 to the upper bound of the PostgreSQL `integer` type."""


@with_config(ConfigDict(extra="forbid"))
class L10nWrite(TypedDict):
    """Text entered by a member: French is required, English is optional."""

    fr: Text
    en: NotRequired[Text]


class ReadSchema(BaseModel):
    """Data returned by the API, built from a table model."""

    model_config = ConfigDict(from_attributes=True)


class WriteSchema(BaseModel):
    """Data sent to the API. Unknown fields are rejected."""

    model_config = ConfigDict(extra="forbid")
