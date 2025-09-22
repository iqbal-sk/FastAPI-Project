from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db


def get_session(db: Session = Depends(get_db)) -> Session:
    return db


def get_current_user():  # skeleton; to be implemented with JWT and DB lookup
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Implemented")

