"""Order (Sipariş) veritabanı modeli."""

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from app.models.user import User


class OrderStatus(str, Enum):
    """Sipariş durum seçenekleri."""

    pending = "pending"      # Beklemede
    active = "active"        # Aktif / Onaylı
    shipped = "shipped"      # Kargoya verildi
    delivered = "delivered"  # Teslim edildi
    cancelled = "cancelled"  # İptal edildi


class Order(SQLModel, table=True):
    """Sipariş tablosu."""

    __tablename__ = "orders"

    id: Optional[int] = Field(default=None, primary_key=True)
    status: OrderStatus = Field(
        default=OrderStatus.pending,
        index=True,
        description="Sipariş durumu",
    )
    total_amount: Decimal = Field(
        decimal_places=2,
        ge=0,
        description="Toplam sipariş tutarı (TL)",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Oluşturulma zamanı (UTC)",
    )

    # Yabancı anahtar
    user_id: int = Field(
        foreign_key="users.id",
        description="Siparişin sahibi kullanıcının ID'si",
    )

    # İlişkiler
    user: Optional["User"] = Relationship(back_populates="orders")
