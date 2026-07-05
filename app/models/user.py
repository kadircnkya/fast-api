"""User (Kullanıcı) veritabanı modeli."""

from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from app.models.order import Order


class User(SQLModel, table=True):
    """Kullanıcı tablosu."""

    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(
        unique=True,
        index=True,
        description="Kullanıcı adı (benzersiz)",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Oluşturulma zamanı (UTC)",
    )

    # İlişkiler
    orders: list["Order"] = Relationship(back_populates="user")
