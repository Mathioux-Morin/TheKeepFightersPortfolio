# Copyright (c) 2026 Mathieu MORIN, Mathias GARAIOS
# SPDX-License-Identifier: MIT
"""Tests of the ORM models on a real PostgreSQL database.

They need `TEST_DATABASE_URL`, the URL of a PostgreSQL server whose user can create databases,
and are skipped without it. They work in a temporary database, created from `db/init/` and
`db/seed/` then dropped: the other databases of the server are never touched.
"""

import os
from datetime import UTC, date, datetime
from pathlib import Path
from uuid import uuid4
lazy from collections.abc import Iterator

import psycopg
import pytest
from psycopg import sql
from sqlalchemy import create_engine, inspect, make_url
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, SQLModel, col, select
lazy from sqlalchemy import Engine

from routers.schemas import (
    AttachmentRead,
    ExperienceRead,
    LinkKindRead,
    LinkRead,
    MasteredSkillRead,
    ProfileRead,
    ProjectRead,
)
from service.db import models
from service.db.models import Masters, Media, Profile, Project, Shows, Skill, User, WorksOn
from tests.conftest import PASSWORD, pgcrypto_hash

DB_DIR = Path(__file__).parents[2] / "db"
SCRIPTS = [*sorted((DB_DIR / "init").glob("*.sql")), DB_DIR / "seed" / "dev_seed.sql"]
MODELS = [getattr(models, name) for name in models.__all__]


@pytest.fixture(scope="module")
def pg_engine() -> Iterator[Engine]:
    """Temporary PostgreSQL database with the tables of `db/init/` and the seed data."""
    server_url = os.environ.get("TEST_DATABASE_URL")
    if not server_url:
        pytest.skip("TEST_DATABASE_URL is not set")

    name = f"test_models_{uuid4().hex}"
    url = make_url(server_url).set(drivername="postgresql", database=name)
    with psycopg.connect(server_url, autocommit=True) as server:
        server.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            with psycopg.connect(url.render_as_string(hide_password=False)) as connection:
                for script in SCRIPTS:
                    connection.execute(script.read_bytes())
            engine = create_engine(url.set(drivername="postgresql+psycopg"))
            yield engine
            engine.dispose()
        finally:
            server.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name)))


@pytest.fixture
def pg_session(pg_engine: Engine) -> Iterator[Session]:
    """Session whose changes are all rolled back at the end of the test, commits included."""
    with pg_engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


def get_user(session: Session, login: str) -> User:
    """Return a member of the seed data."""
    return session.exec(select(User).where(User.login == login)).one()


def get_project(session: Session, slug: str) -> Project:
    """Return a project of the seed data."""
    return session.exec(select(Project).where(Project.slug == slug)).one()


def check_deferred_triggers(session: Session) -> None:
    """Run the triggers that wait for the end of the transaction, which the tests never reach."""
    connection = session.connection()
    connection.exec_driver_sql("SET CONSTRAINTS ALL IMMEDIATE")
    connection.exec_driver_sql("SET CONSTRAINTS ALL DEFERRED")


def test_every_table_has_a_model(pg_engine: Engine) -> None:
    """No table of the schema is forgotten, and no model is left without a table."""
    assert set(inspect(pg_engine).get_table_names()) == set(SQLModel.metadata.tables)


@pytest.mark.parametrize("model", MODELS)
def test_model_matches_its_table(pg_engine: Engine, model: type[SQLModel]) -> None:
    """Columns, nullability, primary key and foreign keys are the same as in PostgreSQL."""
    table = SQLModel.metadata.tables[str(model.__tablename__)]
    database = inspect(pg_engine)

    assert {column.name: column.nullable for column in table.columns} == {
        column["name"]: column["nullable"] for column in database.get_columns(table.name)
    }
    assert {column.name for column in table.primary_key} == set(
        database.get_pk_constraint(table.name)["constrained_columns"],
    )
    assert {(key.parent.name, key.target_fullname, key.ondelete) for key in table.foreign_keys} == {
        (
            key["constrained_columns"][0],
            f"{key['referred_table']}.{key['referred_columns'][0]}",
            key["options"].get("ondelete"),
        )
        for key in database.get_foreign_keys(table.name)
    }


@pytest.mark.parametrize("model", MODELS)
def test_every_table_can_be_read(pg_session: Session, model: type[SQLModel]) -> None:
    """Each table returns the rows of the seed data, and their relations load."""
    rows = pg_session.exec(select(model)).all()

    assert rows
    for row in rows:
        for relationship in inspect(model).relationships:
            getattr(row, relationship.key)


def test_read_schemas_accept_the_stored_data(pg_session: Session) -> None:
    """Every row of the seed data can be returned by the API."""
    for user in pg_session.exec(select(User)):
        assert user.profile is not None
        ProfileRead.model_validate(user.profile)
        for attachment in user.profile.attachments:
            AttachmentRead.model_validate(attachment)
        for link in user.social_links:
            LinkRead.model_validate(link)
            LinkKindRead.model_validate(link.link_kind)
        for skill in user.skills:
            MasteredSkillRead.model_validate(skill)
        for experience in user.experiences:
            ExperienceRead.model_validate(experience)
    for project in pg_session.exec(select(Project)):
        ProjectRead.model_validate(project)


def test_public_schemas_hide_contact_details_and_pending_members(pg_session: Session) -> None:
    """The contact details are left out of the profile, and the guests out of the project."""
    profile = ProfileRead.model_validate(get_user(pg_session, "panda").profile).model_dump_json()
    project = get_project(pg_session, "ctf-toolkit")

    assert "panda@example.com" not in profile
    assert "+33600000001" not in profile
    assert "pending" in {member.status for member in project.members}
    assert {member.status for member in ProjectRead.model_validate(project).members} == {"accepted"}


def test_level_is_computed_from_the_score(pg_session: Session) -> None:
    """PostgreSQL fills the level when a score is added, then when it changes."""
    user = get_user(pg_session, "hugo")
    skill = pg_session.exec(select(Skill).where(col(Skill.name)["fr"].astext == "Docker")).one()
    assert user.id is not None
    assert skill.id is not None
    mastered = Masters(user_id=user.id, skill_id=skill.id, score=10)
    pg_session.add(mastered)
    pg_session.flush()
    assert mastered.level == "beginner"

    mastered.score = 80
    pg_session.flush()
    assert mastered.level == "expert"


def test_empty_translated_text_is_stored_as_null(pg_session: Session) -> None:
    """None becomes a SQL NULL, not the JSON value `null` rejected by the l10n domain."""
    profile = get_user(pg_session, "panda").profile
    assert profile is not None
    assert profile.now is not None

    profile.now = None
    pg_session.flush()

    assert pg_session.exec(select(Profile.user_id).where(col(Profile.now).is_(None), Profile.slug == "panda-dev")).one()


def test_updated_at_changes_with_the_row(pg_session: Session) -> None:
    """The ORM refreshes `updated_at` on each update."""
    profile = get_user(pg_session, "panda").profile
    assert profile is not None
    before = datetime.now(UTC)

    profile.location = "Paris, France"
    pg_session.flush()

    assert profile.updated_at >= before


def test_create_a_project_with_its_member_skills_and_gallery(pg_session: Session) -> None:
    """A whole project is created, then deleted with its associations, through the relations."""
    user = get_user(pg_session, "panda")
    assert user.id is not None
    skill = pg_session.exec(select(Skill)).first()
    assert skill is not None
    media = Media(owner=user, storage_key="new.webp", mime_type="image/webp", size_bytes=1, alt={"fr": "Image"})
    project = Project(
        slug="new-project",
        title={"fr": "Nouveau projet"},
        summary={"fr": "Résumé"},
        started_on=date(2026, 1, 1),
        skills=[skill],
    )
    pg_session.add_all([media, project])
    pg_session.flush()
    project_id = project.id
    assert project_id is not None
    project.members.append(WorksOn(project_id=project_id, user_id=user.id, status="accepted"))
    project.gallery.append(Shows(project_id=project_id, media_id=media.id))
    pg_session.flush()
    check_deferred_triggers(pg_session)

    pg_session.delete(project)
    pg_session.flush()
    check_deferred_triggers(pg_session)

    assert pg_session.get(Project, project_id) is None
    assert pg_session.get(WorksOn, (project_id, user.id)) is None
    assert pg_session.get(Media, media.id) is not None


def test_user_of_a_project_cannot_be_deleted(pg_session: Session) -> None:
    """The ORM lets PostgreSQL refuse to delete a user who is a member of a project."""
    pg_session.delete(get_user(pg_session, "panda"))

    with pytest.raises(IntegrityError, match="works_on"):
        pg_session.flush()


def test_deleting_a_user_keeps_their_media(pg_session: Session) -> None:
    """The rows of the user are deleted, but their media stay, without an owner."""
    user = User(login="leaver", password_hash=pgcrypto_hash(PASSWORD))
    media = Media(owner=user, storage_key="kept.webp", mime_type="image/webp", size_bytes=1, alt={"fr": "Image"})
    pg_session.add(media)
    pg_session.flush()
    user_id = user.id
    assert user_id is not None
    user.profile = Profile(
        user_id=user_id,
        slug="leaver",
        display_name="Leaver",
        headline={"fr": "Titre"},
        bio={"fr": "Bio"},
    )
    pg_session.flush()

    pg_session.delete(user)
    pg_session.flush()
    pg_session.expire_all()

    assert pg_session.get(Profile, user_id) is None
    assert media.owner_id is None
