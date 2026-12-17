# TheKeepFighters Portfolio — REST API

FastAPI REST API of the TheKeepFighters portfolio. It manages the data of each person shown in the portfolio and authenticates people with a login and password (JWT token).

## Table of contents

1. [Requirements](#requirements)
2. [Installation](#installation)
3. [Database](#database)
4. [Configuration](#configuration)
5. [Running](#running)
6. [Code quality](#code-quality)
7. [Architecture](#architecture)
8. [Endpoints](#endpoints)
   1. [Authentication](#authentication)
   2. [Protected routes](#protected-routes)

---

## Requirements

* Python 3.15 or later
* [uv](https://docs.astral.sh/uv/) (package manager)
* Docker (for the PostgreSQL database, see [`db/`](../db))

---

## Installation

1. Clone the repository:

    ```bash
    git clone <repository_url>
    cd TheKeepFightersPortfolio/api
    ```

2. Install the dependencies:

    ```bash
    uv sync
    ```

3. Create and fill in the environment file (see [Configuration](#configuration)):

    ```bash
    cp .env.example .env
    ```

---

## Database

The PostgreSQL 19 database runs in a container defined in [`db/`](../db). The scripts in [`db/init/`](../db/init) create the tables on first start, in the order of their number prefix: tables, functions, triggers, reference data.

```bash
cd ../db
cp .env.example .env          # fill in POSTGRES_PASSWORD
docker compose up -d --build
docker compose ps             # wait for the "healthy" status
```

> **Notes:**
>
> * If port `5432` is already in use (another PostgreSQL), change `POSTGRES_PORT` in `db/.env` and the port of `DATABASE_URL` in `api/.env` (e.g. `5433`).
> * The init scripts only run when the data volume is empty. To run them again: `docker compose down -v` (**deletes all data**).

**Without Docker** (existing PostgreSQL 19 server, empty database): run every script in the order of its number prefix, from the root of the repository. `ON_ERROR_STOP` stops at the first error instead of running the next commands.

```bash
for f in db/init/*.sql; do psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$f" || break; done
```

### Development seed data

[`db/seed/`](../db/seed) fills a development database with fictitious content: four members (one with a hidden portfolio and no CV nor links), skills, experiences, projects (a draft, an ongoing one, a group one with a pending invitation) and their images. **Never run it in production**: it is not copied into the Docker image.

From the root of the repository, once the database is `healthy`:

```bash
db/seed/seed.sh                              # Docker: runs in the db container
DATABASE_URL=postgresql://... db/seed/seed.sh  # without Docker: needs psql
```

The script copies the demo files of `db/seed/media/` into `uploads/` (ignored by Git, `UPLOADS_DIR` to change it), then runs `dev_seed.sql` in one transaction. It can be run again: it creates no duplicates and keeps the rows changed by hand. Every seed member (`panda`, `mathioux`, `camille`, `hugo`) logs in with the password `demo-password`.

### `users`

People allowed to log in. Accounts are not created through the API: they are added directly in the database.

| Column                | Type          | Description                                  |
|-----------------------|---------------|----------------------------------------------|
| `idUser`              | integer (PK)  | Auto-incremented id, carried by the token    |
| `login`               | text (unique) | Login                                        |
| `password_hash`       | text          | bcrypt hash of the password (via `pgcrypto`) |
| `password_changed_at` | timestamptz   | Last password change                         |

The other tables are described in the [data dictionary](../docs/database/data_dictionary.md).

**Add a user:**

```bash
docker compose exec db psql -U portfolio -d portfolio
```

```sql
INSERT INTO users (login, password_hash)
VALUES ('jdoe', crypt('password', gen_salt('bf', 12)));
```

> **Note:** bcrypt only uses the first 72 bytes of the password.

---

## Configuration

All variables live in `.env`:

| Variable                          | Description                                        | Example                                                    |
|-----------------------------------|----------------------------------------------------|------------------------------------------------------------|
| `DATABASE_URL`                    | PostgreSQL connection URL (`postgresql://` format) | `postgresql://portfolio:password@localhost:5432/portfolio` |
| `JWT_SECRET_KEY`                  | Secret key used to sign the JWT tokens             | `openssl rand -hex 32`                                     |
| `JWT_ALGORITHM`                   | JWT signing algorithm (default: `HS256`)           | `HS256`                                                    |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime in minutes (default: `30`)          | `30`                                                       |

`DATABASE_URL` uses the values of `db/.env`: `postgresql://POSTGRES_USER:POSTGRES_PASSWORD@localhost:POSTGRES_PORT/POSTGRES_DB`.

> ⚠️ **Warning:** Never share your `.env` file.

---

## Running

```bash
# Development (auto-reload)
uv run uvicorn my_api:app --env-file .env --reload

# Production, behind a reverse proxy serving the API under /api (e.g. nginx)
uv run uvicorn my_api:app --env-file .env --root-path /api
```

The interactive Swagger documentation is available at: `http://127.0.0.1:8000/docs`

> **Note:** User-facing texts (Swagger description, error messages) are written in French.

---

## Code quality

```bash
uv run ruff check     # linter
uv run ty check       # type checking
uv run pytest         # tests
```

The tests of the ORM models need a real PostgreSQL 19 server and are skipped without `TEST_DATABASE_URL`. They create a temporary database from [`db/init/`](../db/init) and [`db/seed/`](../db/seed), then drop it: the development database, on the same server, is not touched.

```bash
TEST_DATABASE_URL=postgresql://portfolio:password@localhost:5432/portfolio uv run pytest
```

In PowerShell, set the variable first: `$env:TEST_DATABASE_URL = "postgresql://..."`.

---

## Architecture

```text
.
├── my_api.py                        # FastAPI entry point
├── pyproject.toml                   # Project dependencies and metadata (uv)
├── ruff.toml                        # Ruff linter configuration
├── routers/                         # Router layer (HTTP)
│   ├── authentication.py            # JWT authentication route
│   └── schemas/                     # Pydantic request and response models
│       ├── base.py                  # Base classes and shared types (translated text, slug, URL)
│       ├── experience.py            # Experiences
│       ├── link.py                  # Link kinds, links of a member or an experience
│       ├── media.py                 # Uploaded files, profile picture and CVs
│       ├── profile.py               # Profiles
│       ├── project.py               # Projects, members and gallery
│       ├── skill.py                 # Skill catalog and skills of a member
│       ├── token.py                 # Token schema
│       └── user.py                  # Login credentials (UserLogin)
├── service/                         # Business layer
│   ├── auth/
│   │   └── security.py              # bcrypt check, JWT token creation and decoding
│   ├── db/                          # Database access (PostgreSQL / SQLModel)
│   │   ├── database.py              # Engine and session management
│   │   └── models/                  # ORM models, one file per SQL table
│   │       └── types.py             # Types shared by the models (enumerated values, L10n)
│   └── settings/                    # Environment variable loading
│       ├── auth.py
│       └── database.py
└── tests/                           # pytest tests (in-memory SQLite, PostgreSQL for the models)
```

---

## Endpoints

### Authentication

Issues the JWT token required to access protected routes.

| Method | Path          | Description                              | Code      |
|--------|---------------|------------------------------------------|-----------|
| POST   | `/auth/token` | Issues a token from a login and password | 200 / 401 |

**`POST /auth/token` body:**

```json
{
  "login": "jdoe",
  "password": "password"
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

Error codes: `401` (wrong login or password), `422` (invalid body).

The token only carries the user id:

| Claim | Description                  |
|-------|------------------------------|
| `sub` | User id (`users.idUser`)     |
| `iss` | Issuer: `thekeepfighters-portfolio` |
| `iat` | Issued at                    |
| `exp` | Expiration date              |

---

### Protected routes

Protected routes expect the `Authorization: Bearer <token>` header. The `get_current_user_id` dependency provides the id of the logged-in user:

```python
from typing import Annotated

from fastapi import Depends

from service.auth.security import get_current_user_id


@router.get("/me")
async def read_me(user_id: Annotated[int, Depends(get_current_user_id)]) -> dict[str, int]:
    return {"id": user_id}
```

Error codes: `401` (missing, invalid or expired token, or token from another issuer).
