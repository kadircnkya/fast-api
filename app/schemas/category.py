from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator


class CategoryBase(BaseModel):
    name: str
    slug: str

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


class CategoryCreate(CategoryBase):
    """Yeni kategori oluşturmak için gerekli alanlar."""
    pass


class CategoryUpdate(BaseModel):
    """Kategori güncellemek için (tüm alanlar isteğe bağlı)."""
    name: Optional[str] = None
    slug: Optional[str] = None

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


class CategoryRead(CategoryBase):
    """API yanıtında dönen kategori verisi."""
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
