from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Handles SQLite threading quirks cleanly while remaining compliant with PostgreSQL
connect_args = {"check_same_thread": False, "timeout": 30} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

if settings.DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=30000")
        except Exception:
            pass
        finally:
            cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def migrate_db_schema(engine_instance=engine):
    """Safely adds any missing columns from SQLAlchemy models into existing database tables."""
    from sqlalchemy import text
    try:
        with engine_instance.connect() as conn:
            for table_name, table in Base.metadata.tables.items():
                if engine_instance.url.drivername.startswith("sqlite"):
                    try:
                        res = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
                        existing_cols = {row[1] for row in res}
                        for col in table.columns:
                            if col.name not in existing_cols:
                                col_type = col.type.compile(engine_instance.dialect)
                                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col.name} {col_type}"))
                    except Exception:
                        pass
            conn.commit()
    except Exception:
        pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
