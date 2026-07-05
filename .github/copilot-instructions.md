# FastShop API — Copilot Instructions

Bu dosya, GitHub Copilot'un fastshop-api projesi için bağlam, kurallar ve kodlama
standartlarını anlamasını sağlar. Kod üretirken bu talimatlara uymak zorunludur.

---

## 📌 Proje Genel Bakış

**FastShop API**, FastAPI tabanlı bir e-ticaret ürün servisidir.  
Geliştirme aşamasında SQLite, üretimde PostgreSQL kullanımına uygun şekilde tasarlanmıştır.

| Özellik | Değer |
|---------|-------|
| **Framework** | FastAPI ≥ 0.139 |
| **ORM / DB** | SQLModel + SQLite (geliştirme) |
| **Validation** | Pydantic v2 |
| **Python** | ≥ 3.12 |
| **Paket Yöneticisi** | `uv` |
| **Sunucu** | Uvicorn (`--reload` geliştirmede) |

---

## 📁 Klasör Yapısı

```
fastshop-api/
├── app/
│   ├── main.py          # FastAPI uygulaması, lifespan, router kayıtları
│   ├── core/
│   │   └── config.py    # Pydantic Settings (ortam değişkenleri, .env)
│   ├── db/
│   │   └── session.py   # SQLite engine, create_db_and_tables, get_session
│   ├── models/          # SQLModel tablo modelleri (veritabanı şeması)
│   │   ├── category.py
│   │   └── product.py
│   ├── schemas/         # Pydantic v2 istek/yanıt şemaları
│   │   ├── category.py  # CategoryCreate, CategoryRead, CategoryUpdate
│   │   └── product.py   # ProductCreate, ProductRead, ProductUpdate
│   └── routers/         # FastAPI router'ları (endpoint tanımları)
│       ├── categories.py
│       └── products.py
├── pyproject.toml       # Proje meta verisi ve bağımlılıklar (uv ile yönetilir)
├── .env                 # Ortam değişkenleri (asla commit etme)
└── fastshop.db          # SQLite veritabanı dosyası (asla commit etme)
```

---

## 🏛️ Mimari Kurallar

### Katman Sorumluluğu

| Katman | Klasör | Sorumluluk |
|--------|--------|------------|
| **Router** | `app/routers/` | HTTP isteklerini karşılar, iş mantığını çağırır, HTTP yanıtı döner |
| **Schema** | `app/schemas/` | Gelen veri doğrulama ve giden veri serializasyonu |
| **Model** | `app/models/` | Veritabanı tablo tanımları — iş mantığı içermez |
| **DB** | `app/db/` | Bağlantı yönetimi ve oturum bağımlılığı |
| **Core** | `app/core/` | Uygulama geneli ayarlar ve yardımcılar |

### Altın Kurallar

1. **Router'larda doğrudan `Session` import etme** — her zaman `Depends(get_session)` kullan.
2. **Model dosyalarına iş mantığı ekleme** — modeller yalnızca alan tanımı içerir.
3. **`schemas/` ile `models/` ayrımını koru** — API yanıtı için `Read` şemalarını kullan; SQLModel nesnelerini doğrudan döndürme.
4. **Her yeni model `app/models/__init__.py`'ye import edilmeli** — aksi hâlde `SQLModel.metadata` tabloyu tanımaz.
5. **Her yeni router `app/main.py`'de `include_router` ile kayıt edilmeli**.

---

## 🔗 API Konvansiyonları

### URL Yapısı

```
/api/v1/{kaynak_çoğul}
/api/v1/{kaynak_çoğul}/{id}
```

**Örnekler:**
- `GET  /api/v1/products`
- `POST /api/v1/products`
- `GET  /api/v1/products/{product_id}`
- `PUT  /api/v1/products/{product_id}`
- `DELETE /api/v1/products/{product_id}`

### HTTP Durum Kodları

| İşlem | Başarı Kodu | Hata Kodları |
|-------|-------------|-------------|
| GET (liste/tek) | `200 OK` | `404 Not Found` |
| POST | `201 Created` | `409 Conflict` (slug çakışması) |
| PUT | `200 OK` | `404 Not Found`, `409 Conflict` |
| DELETE | `204 No Content` | `404 Not Found` |

### Sayfalama

Tüm liste endpoint'leri `limit` ve `offset` query param'larını destekler:

```python
limit: int = Query(default=20, ge=1, le=100, description="Sayfa başı kayıt sayısı")
offset: int = Query(default=0, ge=0, description="Atlanacak kayıt sayısı")
```

---

## 🗄️ Veritabanı & Model Kuralları

### SQLModel Modeli Yazma

```python
from typing import Optional
from sqlmodel import Field, SQLModel

class MyResource(SQLModel, table=True):
    __tablename__ = "my_resources"  # her zaman açıkça belirt

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, description="Türkçe alan açıklaması")
    slug: str = Field(unique=True, index=True, description="URL dostu tanımlayıcı")
```

### `created_at` Alanı

UTC timestamp için standart kalıp:

```python
from datetime import datetime, timezone
from sqlmodel import Field

created_at: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc),
    description="Oluşturulma zamanı (UTC)",
)
```

### İlişkiler

`Relationship` kullanırken döngüsel import'tan kaçınmak için `TYPE_CHECKING` kullan:

```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.other import Other
```

---

## ✅ Pydantic v2 Şema Kuralları

### Şema Üçlüsü

Her kaynak için üç şema yaz:

| Sınıf | Kullanım | Zorunlu Alanlar |
|-------|----------|-----------------|
| `XxxCreate` | `POST` body | Tüm zorunlu alanlar |
| `XxxUpdate` | `PUT` body | Tüm alanlar `Optional` |
| `XxxRead` | API yanıtı | `id` dahil tüm alanlar |

`XxxRead` şemalarında her zaman ekle:

```python
model_config = {"from_attributes": True}
```

### Slug Doğrulama

Tüm slug alanlarında bu validator kullanılır:

```python
@field_validator("slug")
@classmethod
def slug_must_be_lowercase(cls, v: str) -> str:
    import re
    if not re.match(r"^[a-z0-9-]+$", v):
        raise ValueError(
            "Slug yalnızca küçük harf (a-z), rakam (0-9) ve tire (-) içerebilir."
        )
    return v
```

### Kısmi Güncelleme Paterni

`PUT` için her zaman `model_dump(exclude_unset=True)` kullan:

```python
update_data = resource_in.model_dump(exclude_unset=True)
resource.sqlmodel_update(update_data)
```

---

## 🔧 Router Yazma Şablonu

Yeni bir kaynak eklerken aşağıdaki şablonu takip et:

```python
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.my_resource import MyResource
from app.schemas.my_resource import MyResourceCreate, MyResourceRead, MyResourceUpdate

router = APIRouter(
    prefix="/my-resources",
    tags=["Kaynak Adı (Türkçe)"],
)

SessionDep = Annotated[Session, Depends(get_session)]
```

Her endpoint'te `summary` ve `description` parametrelerini Türkçe yaz:

```python
@router.get(
    "/",
    response_model=list[MyResourceRead],
    summary="Kaynakları Listele",
    description="Sistemdeki tüm kaynakları sayfalama ile getirir.",
)
```

---

## ⚙️ Ayarlar ve Ortam Değişkenleri

`app/core/config.py` içindeki `Settings` sınıfına yeni ayar ekle:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    YENI_AYAR: str = "varsayılan_değer"
```

`.env` dosyasında override et:

```env
YENI_AYAR=özel_değer
DATABASE_URL=sqlite:///./fastshop.db
```

> ⚠️ `.env` ve `fastshop.db` dosyaları asla Git'e commit edilmez.

---

## 🚀 Geliştirme Komutları

```bash
# Bağımlılık ekle
uv add <paket-adı>

# Sunucuyu başlat (hot-reload ile)
uv run uvicorn app.main:app --reload

# Belirli bir port ile
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Faydalı URL'ler

| URL | Açıklama |
|-----|---------|
| `http://localhost:8000/` | Sağlık kontrolü |
| `http://localhost:8000/docs` | Swagger UI (interaktif) |
| `http://localhost:8000/redoc` | ReDoc (okunabilir) |
| `http://localhost:8000/openapi.json` | Ham OpenAPI şeması |

---

## 🚫 Yapma Listesi

- `from app.models.X import X` ile şema dosyalarında model import **etme** — katmanları karıştırır.
- Router'larda `session = Session(engine)` ile manuel oturum **açma** — `Depends(get_session)` kullan.
- `Optional` yerine `| None` sözdizimini Python 3.9 altında **kullanma**.
- `app/models/__init__.py`'yi güncellemeden yeni model **ekleme**.
- `XxxRead` şemasında `model_config = {"from_attributes": True}` **unutma**.
- Hata mesajlarını İngilizce **yazma** — tüm kullanıcıya yönelik mesajlar Türkçe olmalı.

---

## 📝 Kod Stili

- **Docstring dili:** Türkçe (kullanıcıya yönelik, Swagger'da görünür)
- **Değişken / fonksiyon isimleri:** `snake_case`, İngilizce
- **Sınıf isimleri:** `PascalCase`, İngilizce
- **Satır uzunluğu:** 88 karakter (Black standardı)
- **Import sırası:** stdlib → third-party → local (her grup arasında boş satır)
