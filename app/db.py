"""Дерекқорға қосылу."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL

# pool_pre_ping — әр сұраныс алдында байланысты тексереді (DB қайта қосылса да жұмыс істейді)
# connect_timeout=3 — DB жоқ болса, 3 секундтан кейін қате береді (қосымша қатып қалмайды)
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 3},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


_tables_ready = False


def ensure_tables():
    """Кестелерді бір рет құрады. DB әлі дайын болмаса, келесі сұраныста қайта тырысады."""
    global _tables_ready
    if not _tables_ready:
        from . import models  # noqa: F401  (кестелер Base-ке тіркелуі үшін)
        Base.metadata.create_all(engine)
        _tables_ready = True


def get_db():
    """FastAPI dependency: әр сұранысқа жеке сессия."""
    ensure_tables()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
