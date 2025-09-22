from typing import Optional
import logging

from sqlmodel import Session

from app.models.user import User
from app.core.security import get_password_hash
from app.repositories.user_repository import UserRepository


class UserService:
    logger = logging.getLogger("app.services.user_service")
    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        return UserRepository.get_by_email(db, email)

    @staticmethod
    def create_user(db: Session, email: str, password: str) -> User:
        UserService.logger.debug("Hashing password and creating user", extra={"email": email})
        hashed = get_password_hash(password)
        user = UserRepository.create(db, email=email, hashed_password=hashed)
        UserService.logger.debug("User created in repository", extra={"user_id": user.id})
        return user
