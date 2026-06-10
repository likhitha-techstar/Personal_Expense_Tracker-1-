import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings


def _build_postgres_url():
    return (
        f"postgresql+psycopg2://{settings.DB_USER}:{settings.DB_PASSWORD}"
        f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
    )


def _build_sqlite_url():
    db_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "expense_tracker.db"
    )
    db_path = os.path.normpath(db_path)
    return f"sqlite:///{db_path}"


def _make_engine():
    pg_url = _build_postgres_url()
    try:
        eng = create_engine(
            pg_url,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
            pool_recycle=300,
            connect_args={"connect_timeout": 10, "options": "-c timezone=utc"},
            echo=False,
        )
        # Verify the connection works
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        print(f"✅ Connected to YugabyteDB/PostgreSQL at {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
        return eng, "postgres"
    except Exception as e:
        print(f"⚠️  YugabyteDB not reachable ({settings.DB_HOST}:{settings.DB_PORT}): {e}")
        print("✅ Falling back to SQLite")
        sqlite_url = _build_sqlite_url()
        print(f"   SQLite path: {sqlite_url}")
        eng = create_engine(
            sqlite_url,
            connect_args={"check_same_thread": False},
            echo=False,
        )
        return eng, "sqlite"


engine, DB_TYPE = _make_engine()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=True,
    bind=engine,
)

Base = declarative_base()


def get_db():
    """Yields a DB session per request; always commits + closes."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def test_connection():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()")).fetchone()
            version = result[0] if result else "SQLite"
            print(f"✅ DB connected: {str(version)[:80]}")
    except Exception as exc:
        print(f" DB connection test failed: {exc}")
        raise