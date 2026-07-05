from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(
    prefix="/products",
    tags=["Ürünler"],
)

SessionDep = Annotated[Session, Depends(get_session)]


@router.get(
    "/",
    response_model=list[ProductRead],
    summary="Ürünleri Listele",
    description="Sistemdeki tüm ürünleri sayfalama ile getirir.",
)
def list_products(
    session: SessionDep,
    limit: int = Query(default=20, ge=1, le=100, description="Sayfa başı kayıt sayısı"),
    offset: int = Query(default=0, ge=0, description="Atlanacak kayıt sayısı"),
) -> list[ProductRead]:
    products = session.exec(select(Product).offset(offset).limit(limit)).all()
    return list(products)


@router.post(
    "/",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni Ürün Oluştur",
    description="Yeni bir ürün kaydı oluşturur. Slug benzersiz olmalıdır.",
)
def create_product(product_in: ProductCreate, session: SessionDep) -> Product:
    # Slug çakışması kontrolü
    existing = session.exec(
        select(Product).where(Product.slug == product_in.slug)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"'{product_in.slug}' slug'ına sahip bir ürün zaten mevcut.",
        )
    product = Product.model_validate(product_in)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.get(
    "/{product_id}",
    response_model=ProductRead,
    summary="Ürün Getir",
    description="Verilen ID'ye sahip ürünü getirir.",
)
def get_product(product_id: int, session: SessionDep) -> Product:
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID={product_id} olan ürün bulunamadı.",
        )
    return product


@router.put(
    "/{product_id}",
    response_model=ProductRead,
    summary="Ürün Güncelle",
    description="Verilen ID'ye sahip ürünün belirtilen alanlarını günceller.",
)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    session: SessionDep,
) -> Product:
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID={product_id} olan ürün bulunamadı.",
        )
    # Slug çakışması kontrolü (başka bir kayıt için)
    if product_in.slug and product_in.slug != product.slug:
        existing = session.exec(
            select(Product).where(Product.slug == product_in.slug)
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"'{product_in.slug}' slug'ına sahip bir ürün zaten mevcut.",
            )
    update_data = product_in.model_dump(exclude_unset=True)
    product.sqlmodel_update(update_data)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Ürün Sil",
    description="Verilen ID'ye sahip ürünü kalıcı olarak siler.",
)
def delete_product(product_id: int, session: SessionDep) -> None:
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID={product_id} olan ürün bulunamadı.",
        )
    session.delete(product)
    session.commit()
