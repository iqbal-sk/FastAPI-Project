**Expense Tracker API (Teaching Skeleton)**

- Goal: help you learn how real-world FastAPI apps are structured, with just enough scaffolding to be productive without hiding important concepts.

SECTION: Python Version
- Recommended: Python 3.11.x for stability in class (see `.python-version`).
- If using pyenv:
  - `pyenv install -s 3.11.8 && pyenv local 3.11.8`
  - Verify: `python --version` → `Python 3.11.8`

SECTION: Quick Start
- Copy `.env.example` → `.env` and adjust if needed.
- Start DB: `docker compose -f docker/docker-compose.yml up -d` (Postgres + Adminer)
- Create venv + install: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- Run API: `uvicorn app.main:app --reload`
- Run tests: `pytest -q` or `python app/main.py` (delegates to pytest). Most tests fail until you implement endpoints.

SECTION: Endpoints (Roadmap)
- `POST /auth/register` — create user (implemented as a reference)
- `POST /auth/login` — return JWT access token
- `POST /expenses` — create (auth)
- `GET /expenses` — list with filters
- `GET /expenses/{id}` — detail
- `PUT /expenses/{id}` — full update
- `PATCH /expenses/{id}` — partial update
- `DELETE /expenses/{id}` — delete
- `GET /analytics/summary` — totals by category (auth)

SECTION: High-Level Architecture
Client → Router → Service → Repository → Database
        ↘ Schema-IN         ↗ Schema-OUT

- Router (HTTP): translates HTTP ↔ Python, validates requests using Schemas, returns responses using Schemas.
- Service (Business rules): decides what should happen (e.g., unique email, ownership checks, filtering). No HTTP or SQL here.
- Repository (Data access): talks to the DB using SQLModel/SQLAlchemy. No business rules or HTTP.
- Models (DB tables): SQLModel classes that match database tables.
- Schemas (API shapes): Pydantic models for request/response payloads.

SECTION: Folder-by-Folder Guide
- app/main.py
  - Creates the FastAPI app, includes routers, exposes `/health`.
  - Running this file calls pytest so you can run tests without learning pytest flags.

- app/routers/
  - Put: endpoint functions, parameter parsing, status codes.
  - Don’t put: SQL or complex logic — call services instead.
  - Mini example:
    ```py
    @router.post("/auth/register", response_model=UserRead, status_code=201)
    def register(payload: UserCreate, db: Session = Depends(get_db)):
        user = UserService.create_user(db, payload.email, payload.password)
        return UserRead.model_validate(user)
    ```

- app/services/
  - Put: business decisions (e.g., ensure unique email, hash password, check ownership, build filters).
  - Don’t put: request/response objects or HTTP status handling; don’t import FastAPI here.
  - Mini example:
    ```py
    class UserService:
        @staticmethod
        def create_user(db, email, password):
            if UserRepository.get_by_email(db, email):
                raise ValueError("email exists")
            hashed = get_password_hash(password)
            return UserRepository.create(db, email, hashed)
    ```

- app/repositories/
  - Put: select/insert/update/delete using SQLModel/SQLAlchemy only.
  - Don’t put: business rules; keep methods dumb and focused.
  - Mini example:
    ```py
    class UserRepository:
        @staticmethod
        def get_by_email(db, email):
            return db.exec(select(User).where(User.email == email)).first()
    ```

- app/models/
  - SQLModel classes that map to database tables (users, expenses).

- app/schemas/
  - Pydantic models that define what the API accepts/returns (never return hashed_password).
  - They can be stricter than DB (e.g., `amount > 0`).

- app/db/
  - DB engine and session dependency. You’ll use `Depends(get_db)` in routers.

- app/core/
  - Settings/config and security helpers (password hashing, later JWT creation/validation).

- tests/
  - `tests/test_auth.py` and `tests/test_expenses.py` state exactly how endpoints should behave.

SECTION: End-to-End Example (Register User)
You can open these files and follow the arrows to see the flow.

1) Request hits Router
   - File: `app/routers/auth.py`
   - Function: `register(payload: UserCreate, db: Session)`
   - Validates JSON against `UserCreate` (email + password) and calls service.

2) Service enforces rules
   - File: `app/services/user_service.py`
   - Checks duplicate email; hashes password; calls repository to insert.

3) Repository talks to DB
   - File: `app/repositories/user_repository.py`
   - Executes select/insert via SQLModel; returns `User` model instance.

4) Router returns response schema
   - File: `app/routers/auth.py`
   - Converts `User` → `UserRead` (id, email, created_at); returns 201 Created.

This is implemented so you have a complete reference to copy.

SECTION: Implement Next Features (Template)
Use this pattern for every new endpoint (e.g., create expense):
1) Define/verify schemas in `app/schemas/...` (Create/Read/Update).
2) Add repository method(s) in `app/repositories/...` for DB I/O.
3) Add service method in `app/services/...` that applies rules, then calls repo.
4) Implement router handler in `app/routers/...` that calls the service and returns the right schema + status code.
5) Run tests and adjust until green.

SECTION: Data Model Cheatsheet
- Users
  - id (PK), email (unique), hashed_password, created_at
- Expenses
  - id (PK), user_id (FK→users.id), amount (>0), currency (default USD), category (FOOD|RENT|TRAVEL|OTHER), note (optional), spent_at, created_at

SECTION: Auth Plan (What you’ll build)
- Login (`POST /auth/login`): verify password and return `{access_token, token_type}` (bearer).
- Tokens: implement `create_access_token` and `decode_access_token` in `app/core/security.py` using `python-jose`.
- Current user dependency: `get_current_user` in `app/deps.py` reads bearer token, loads user via repository.
- Protect routes: add `Depends(get_current_user)` to expenses endpoints.

SECTION: Testing Guide
- Run: `pytest -q`.
- You pass when:
  - Auth: register returns 201 + {id,email,created_at}; login returns 200 + {access_token}.
  - Expenses: unauthenticated create is 401/403; auth CRUD works; filters return expected items; analytics returns totals per category; deleted item returns 404.

SECTION: Test Database Isolation
- Tests run against a dedicated SQLite file `test.db` so every run starts clean.
- How it works:
  - `tests/conftest.py` sets `TESTING=1` and deletes `./test.db` at the start of the test session.
  - `app/db/session.py` detects testing mode and uses `sqlite:///./test.db`.
- Why this matters:
  - Prevents flaky tests due to leftover data (e.g., duplicate emails).
  - Keeps your local dev database separate from test data.

SECTION: Database & Docker
- `docker/docker-compose.yml` launches Postgres + Adminer (web UI at http://localhost:8080).
- `docker/init.sql` creates tables and enum on startup.
- DB URL is built from `.env` via `app/core/config.py`.
- Optional later: add Alembic for migrations if you need schema changes tracked.

SECTION: Which Database Is Used When?
- Tests: SQLite file `sqlite:///./test.db` (auto-created and wiped each run).
- Development (with Docker Postgres up): Postgres using settings from `.env`.
- Development (no Postgres available): fallback to SQLite file `sqlite:///./dev.db` so the app still runs.
- Tables auto-create on first use in all cases.

SECTION: Continuous Integration (GitHub Actions)
- CI runs on pushes and pull requests via `.github/workflows/ci.yml`.
- It sets up Python 3.11, installs requirements, and runs `pytest -q`.
- Note: The workflow will fail until you implement the endpoints covered by tests (only `POST /auth/register` is passing initially). This is intentional for the learning flow.

SECTION: Common Pitfalls
- Don’t return `hashed_password` anywhere — use response schemas (`UserRead`).
- Keep SQL out of routers; call services → repositories.
- Validate inputs with schemas; enforce domain rules in services.
- Keep repositories “dumb” (no business decisions), only data access.

If something is unclear, open the implemented register flow (router → service → repo) and mirror the same structure for login and expenses.
