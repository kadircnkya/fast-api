from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from app.models.category import Category


class Product(SQLModel, table=True):
    """Ürün tablosu."""

    __tablename__ = "products"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(
        index=True,
        description="Ürünün görünen adı (örn: iPhone 15 Pro)",
    )
    slug: str = Field(
        unique=True,
        index=True,
        description="URL dostu benzersiz tanımlayıcı (örn: iphone-15-pro)",
    )
    description: Optional[str] = Field(
        default=None,
        description="Ürün açıklaması (isteğe bağlı)",
    )
    price: Decimal = Field(
        decimal_places=2,
        description="Ürün fiyatı (TL cinsinden, negatif olamaz)",
        ge=0,
    )
    stock_quantity: int = Field(
        default=0,
        description="Mevcut stok adedi (negatif olamaz)",
        ge=0,
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Ürünün oluşturulma zamanı (UTC)",
    )

    # Yabancı anahtar
    category_id: Optional[int] = Field(
        default=None,
        foreign_key="categories.id",
        description="Bağlı kategorinin ID'si",
    )

    # İlişkiler
    category: Optional["Category"] = Relationship(back_populates="products")
