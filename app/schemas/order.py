"""Sipariş şemaları — istek doğrulama ve API yanıtı serializasyonu."""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel

from app.models.order import OrderStatus


class OrderRead(BaseModel):
    """API yanıtında dönen sipariş verisi."""

    id: int
    status: OrderStatus
    total_amount: Decimal
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
