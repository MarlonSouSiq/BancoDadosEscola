from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


def build_engine(database_url: str | None = None):
    url = database_url or settings.DATABASE_URL
    if settings.USE_SQLITE_FALLBACK and not database_url:
        sqlite_path = settings.database_dir / "escola_local.db"
        url = f"sqlite:///{sqlite_path.as_posix()}"

    connect_args = {}
    if url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}

    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args=connect_args,
    )


engine = build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
