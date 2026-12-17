# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Pydantic schemas of the API."""

from routers.schemas.experience import ExperienceRead, ExperienceWrite
from routers.schemas.link import ExperienceLinkWrite, LinkKindRead, LinkRead, SocialLinkWrite
from routers.schemas.media import AttachmentRead, AttachmentWrite, MediaRead, MediaWrite
from routers.schemas.profile import ProfileContactRead, ProfileRead, ProfileWrite
from routers.schemas.project import (
    GalleryImageRead,
    GalleryImageWrite,
    ProjectMemberRead,
    ProjectMemberWrite,
    ProjectRead,
    ProjectWrite,
)
from routers.schemas.skill import MasteredSkillRead, MasteredSkillWrite, SkillRead, SkillWrite
from routers.schemas.token import Token
from routers.schemas.user import UserLogin

__all__ = [
    "AttachmentRead",
    "AttachmentWrite",
    "ExperienceLinkWrite",
    "ExperienceRead",
    "ExperienceWrite",
    "GalleryImageRead",
    "GalleryImageWrite",
    "LinkKindRead",
    "LinkRead",
    "MasteredSkillRead",
    "MasteredSkillWrite",
    "MediaRead",
    "MediaWrite",
    "ProfileContactRead",
    "ProfileRead",
    "ProfileWrite",
    "ProjectMemberRead",
    "ProjectMemberWrite",
    "ProjectRead",
    "ProjectWrite",
    "SkillRead",
    "SkillWrite",
    "SocialLinkWrite",
    "Token",
    "UserLogin",
]
