from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, field_validator


class ProductBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    price: Decimal
    stock_quantity: int = 0
    category_id: Optional[int] = None

    @field_validator("slug")
    @classmethod
    def slug_must_be_lowercase(cls, v: str) -> str:
        """Slug yalnızca küçük harf, rakam ve tire içerebilir."""
        import re
        if not re.match(r"^[a-z0-9-]+$", v):
            raise ValueError(
                "Slug yalnızca küçük harf (a-z), rakam (0-9) ve tire (-) içerebilir."
            )
        return v

    @field_validator("price")
    @classmethod
    def price_must_be_non_negative(cls, v: Decimal) -> Decimal:
        if v < 0:
            raise ValueError("Fiyat negatif olamaz.")
        return v

    @field_validator("stock_quantity")
    @classmethod
    def stock_must_be_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Stok miktarı negatif olamaz.")
        return v


class ProductCreate(ProductBase):
    """Yeni ürün oluşturmak için gerekli alanlar."""
    pass


class ProductUpdate(BaseModel):
    """Ürün güncellemek için (tüm alanlar isteğe bağlı)."""
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    stock_quantity: Optional[int] = None
    category_id: Optional[int] = None

    @field_validator("slug")
    @classmethod
    def slug_must_be_lowercase(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        import re
        if not re.match(r"^[a-z0-9-]+$", v):
            raise ValueError(
                "Slug yalnızca küçük harf (a-z), rakam (0-9) ve tire (-) içerebilir."
            )
        return v

    @field_validator("price")
    @classmethod
    def price_must_be_non_negative(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and v < 0:
            raise ValueError("Fiyat negatif olamaz.")
        return v

    @field_validator("stock_quantity")
    @classmethod
    def stock_must_be_non_negative(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("Stok miktarı negatif olamaz.")
        return v


class ProductRead(ProductBase):
    """API yanıtında dönen ürün verisi."""
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
