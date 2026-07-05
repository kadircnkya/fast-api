"""
Sipariş router'ı.

Kullanıcıya ait siparişleri listeler.
URL pattern: /api/v1/users/{user_id}/orders
"""

from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.user import User
from app.models.order import Order, OrderStatus
from app.schemas.order import OrderRead

router = APIRouter(
    prefix="/users",
    tags=["Siparişler"],
)

SessionDep = Annotated[Session, Depends(get_session)]


@router.get(
    "/{user_id}/orders",
    response_model=list[OrderRead],
    summary="Kullanıcının Siparişlerini Listele",
    description=(
        "Belirtilen kullanıcıya ait siparişleri getirir. "
        "`status` query parametresi ile belirli durumdaki siparişler filtrelenebilir. "
        "Sayfalama için `limit` ve `offset` desteklenir."
    ),
)
def list_user_orders(
    user_id: int,
    session: SessionDep,
    status: Optional[OrderStatus] = Query(
        default=None,
        description="Sipariş durumuna göre filtrele (pending, active, shipped, delivered, cancelled)",
    ),
    limit: int = Query(default=20, ge=1, le=100, description="Sayfa başı kayıt sayısı"),
    offset: int = Query(default=0, ge=0, description="Atlanacak kayıt sayısı"),
) -> list[OrderRead]:
    # Kullanıcı var mı kontrolü
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"ID={user_id} olan kullanıcı bulunamadı.",
        )

    # Sorgu oluştur
    query = select(Order).where(Order.user_id == user_id)

    # Status filtresi varsa uygula
    if status is not None:
        query = query.where(Order.status == status)

    query = query.offset(offset).limit(limit)
    orders = session.exec(query).all()
    return list(orders)
