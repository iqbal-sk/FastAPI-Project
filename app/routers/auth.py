import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlmodel import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger("app.routers.auth")


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    logger.info("Register request received", extra={"email": payload.email})
    existing = UserService.get_by_email(db, payload.email)
    if existing:
        logger.warning("Registration conflict: email already registered", extra={"email": payload.email})
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    user = UserService.create_user(db, email=payload.email, password=payload.password)
    logger.info("User registered successfully", extra={"user_id": user.id, "email": user.email})
    return UserRead(id=user.id, email=user.email, created_at=user.created_at)  # type: ignore[arg-type]


@router.post("/login")
def login():
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)
