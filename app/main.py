from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.db.session import create_db_and_tables
import app.models  # noqa: F401 — SQLModel.metadata'nın modelleri görmesi için
from app.routers import categories, products, orders


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Uygulama başlangıcında DB tablolarını oluştur."""
    create_db_and_tables()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Router'ları kaydet
app.include_router(categories.router, prefix=settings.API_V1_PREFIX)
app.include_router(products.router, prefix=settings.API_V1_PREFIX)
app.include_router(orders.router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Durum"], summary="Sağlık Kontrolü")
def health_check():
    """Servisin ayakta olduğunu doğrular."""
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
