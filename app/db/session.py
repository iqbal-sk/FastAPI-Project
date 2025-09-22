from typing import Generator, Optional
import os

from sqlmodel import create_engine, Session, SQLModel

from app.core.config import settings


_engine = None  # type: Optional[object]
_initialized = False


def _get_engine():
    global _engine
    if _engine is not None:
        return _engine
    # Prefer an isolated SQLite DB during tests
    if settings.testing or os.environ.get("PYTEST_CURRENT_TEST"):
        _engine = create_engine("sqlite:///./test.db", echo=False)
        return _engine
    try:
        _engine = create_engine(settings.database_url, echo=False)
    except Exception:
        # Fallback for local runs if DB driver/server is unavailable
        _engine = create_engine("sqlite:///./dev.db", echo=False)
    return _engine


def _ensure_tables(engine) -> None:
    global _initialized
    if _initialized:
        return
    # Import models to register tables with SQLModel.metadata
    from app.models import user as _u  # noqa: F401
    from app.models import expense as _e  # noqa: F401
    SQLModel.metadata.create_all(engine)
    _initialized = True


def get_db() -> Generator[Session, None, None]:
    engine = _get_engine()
    _ensure_tables(engine)
    with Session(engine) as session:
        yield session
