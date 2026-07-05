from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from app.models.product import Product


class Category(SQLModel, table=True):
    """Ürün kategorisi tablosu."""

    __tablename__ = "categories"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(
        index=True,
        description="Kategorinin görünen adı (örn: Elektronik)",
    )
    slug: str = Field(
        unique=True,
        index=True,
        description="URL dostu benzersiz tanımlayıcı (örn: elektronik)",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Oluşturulma zamanı (UTC)",
    )

    # İlişkiler
    products: list["Product"] = Relationship(back_populates="category")
