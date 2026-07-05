from collections.abc import Generator

from sqlalchemy.orm import Session

from app.database import SessionLocal

# This file gives FastAPI a database session for each request.


def get_db_session() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
