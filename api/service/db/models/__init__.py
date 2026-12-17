# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""ORM models (SQL tables), one file per table.

Tables are created by the scripts in `db/init/`, not by the application: the CHECK constraints,
indexes and triggers are only declared there. Fields: `docs/database/data_dictionary.md`.

PostgreSQL stores the unquoted identifiers in lowercase (idUser becomes iduser), so the
identifiers have a readable Python name (`id`, `user_id`) mapped to the real column name.

Every model is imported here: the relationships refer to each other by class name, so SQLAlchemy
needs all of them to be loaded.
"""

from service.db.models.attaches import Attaches
from service.db.models.experience import Experience
from service.db.models.experience_link import ExperienceLink
from service.db.models.involves import Involves
from service.db.models.link_kind import LinkKind
from service.db.models.masters import Masters
from service.db.models.media import Media
from service.db.models.profile import Profile
from service.db.models.project import Project
from service.db.models.shows import Shows
from service.db.models.skill import Skill
from service.db.models.social_link import SocialLink
from service.db.models.user import User
from service.db.models.uses import Uses
from service.db.models.works_on import WorksOn

__all__ = [
    "Attaches",
    "Experience",
    "ExperienceLink",
    "Involves",
    "LinkKind",
    "Masters",
    "Media",
    "Profile",
    "Project",
    "Shows",
    "Skill",
    "SocialLink",
    "User",
    "Uses",
    "WorksOn",
]
