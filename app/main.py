from fastapi import FastAPI
from fastapi.routing import APIRouter
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.core.logging import setup_logging

# Import real routers explicitly; fail fast if something is misconfigured
from app.routers import auth as auth_router
from app.routers import expenses as expenses_router
from app.routers.expenses import analytics_router


app = FastAPI(title="Expense Tracker API (Skeleton)")

# Initialize logging early
setup_logging(settings.log_level)


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(auth_router.router if hasattr(auth_router, "router") else auth_router)  # type: ignore
app.include_router(expenses_router.router if hasattr(expenses_router, "router") else expenses_router)  # type: ignore
if 'analytics_router' in globals():
    app.include_router(analytics_router)

if __name__ == "__main__":
    # Delegate to pytest so there is a single source of truth for tests
    import sys
    import pathlib
    import pytest

    tests_dir = str(pathlib.Path(__file__).resolve().parent.parent / "tests")
    raise SystemExit(pytest.main([tests_dir, "-q"]))
