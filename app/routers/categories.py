from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(
    prefix="/categories",
    tags=["Kategoriler"],
)

SessionDep = Annotated[Session, Depends(get_session)]


@router.get(
    "/",
    response_model=list[CategoryRead],
    summary="Kategorileri Listele",
    description="Sistemdeki tüm kategorileri sayfalama ile getirir.",
)
def list_categories(
    session: SessionDep,
    limit: int = Query(default=20, ge=1, le=100, description="Sayfa başı kayıt sayısı"),
    offset: int = Query(default=0, ge=0, description="Atlanacak kayıt sayısı"),
) -> list[CategoryRead]:
    categories = session.exec(select(Category).offset(offset).limit(limit)).all()
    return list(categories)


@router.post(
    "/",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni Kategori Oluştur",
    description="Yeni bir kategori kaydı oluşturur. Slug benzersiz olmalıdır.",
)
def create_category(category_in: CategoryCreate, session: SessionDep) -> Category:
    # Slug çakışması kontrolü
    existing = session.exec(
        select(Category).where(Category.slug == category_in.slug)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"'{category_in.slug}' slug'ına sahip bir kategori zaten mevcut.",
        )
    category = Category.model_validate(category_in)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@router.get(
    "/{category_id}",
    response_model=CategoryRead,
    summary="Kategori Getir",
    description="Verilen ID'ye sahip kategoriyi getirir.",
)
def get_category(category_id: int, session: SessionDep) -> Category:
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID={category_id} olan kategori bulunamadı.",
        )
    return category


@router.put(
    "/{category_id}",
    response_model=CategoryRead,
    summary="Kategori Güncelle",
    description="Verilen ID'ye sahip kategorinin belirtilen alanlarını günceller.",
)
def update_category(
    category_id: int,
    category_in: CategoryUpdate,
    session: SessionDep,
) -> Category:
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID={category_id} olan kategori bulunamadı.",
        )
    # Slug çakışması kontrolü (başka bir kayıt için)
    if category_in.slug and category_in.slug != category.slug:
        existing = session.exec(
            select(Category).where(Category.slug == category_in.slug)
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"'{category_in.slug}' slug'ına sahip bir kategori zaten mevcut.",
            )
    update_data = category_in.model_dump(exclude_unset=True)
    category.sqlmodel_update(update_data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Kategori Sil",
    description="Verilen ID'ye sahip kategoriyi kalıcı olarak siler.",
)
def delete_category(category_id: int, session: SessionDep) -> None:
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID={category_id} olan kategori bulunamadı.",
        )
    session.delete(category)
    session.commit()
