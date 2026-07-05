from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Uygulama
    APP_NAME: str = "FastShop API"
    APP_VERSION: str = "0.1.0"
    APP_DESCRIPTION: str = (
        "FastShop — Ürün ve Kategori yönetimi için RESTful API servisi."
    )

    # Veritabanı
    DATABASE_URL: str = "sqlite:///./fastshop.db"

    # API
    API_V1_PREFIX: str = "/api/v1"


settings = Settings()
