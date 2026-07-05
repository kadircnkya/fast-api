from sqlmodel import SQLModel, create_engine, Session
from app.core.config import settings

# SQLite için connect_args gereklidir (thread güvenliği)
connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,  # SQL sorgularını loglamak için True yapın
)


def create_db_and_tables() -> None:
    """Uygulama başlarken tabloları oluşturur."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """FastAPI bağımlılığı: istek başına bir veritabanı oturumu sağlar."""
    with Session(engine) as session:
        yield session
