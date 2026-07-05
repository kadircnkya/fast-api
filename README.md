# FastShop API

FastAPI tabanlı e-ticaret ürün ve kategori yönetimi için RESTful API servisi.

## 🚀 Kurulum

```bash
# Bağımlılıkları kur
uv sync

# Sunucuyu başlat
uv run uvicorn app.main:app --reload
```

## 📚 API Endpoints

### Kategoriler

| Metot | URL | Açıklama |
|-------|-----|----------|
| `GET` | `/api/v1/categories` | Tüm kategorileri listele (sayfalama) |
| `POST` | `/api/v1/categories` | Yeni kategori oluştur |
| `GET` | `/api/v1/categories/{id}` | Tekil kategori getir |
| `PUT` | `/api/v1/categories/{id}` | Kategoriyi güncelle |
| `DELETE` | `/api/v1/categories/{id}` | Kategoriyi sil |

### Ürünler

| Metot | URL | Açıklama |
|-------|-----|----------|
| `GET` | `/api/v1/products` | Tüm ürünleri listele (sayfalama) |
| `POST` | `/api/v1/products` | Yeni ürün oluştur |
| `GET` | `/api/v1/products/{id}` | Tekil ürün getir |
| `PUT` | `/api/v1/products/{id}` | Ürünü güncelle |
| `DELETE` | `/api/v1/products/{id}` | Ürünü sil |

### Siparişler

| Metot | URL | Açıklama |
|-------|-----|----------|
| `GET` | `/api/v1/users/{user_id}/orders` | Kullanıcının siparişlerini listele |

#### `GET /api/v1/users/{user_id}/orders`

Belirtilen kullanıcıya ait siparişleri getirir.

**Path Parametreleri:**

| Parametre | Tip | Açıklama |
|-----------|-----|----------|
| `user_id` | `int` | Kullanıcı ID'si |

**Query Parametreleri:**

| Parametre | Tip | Varsayılan | Açıklama |
|-----------|-----|------------|----------|
| `status` | `string` | — | Sipariş durumu filtresi: `pending`, `active`, `shipped`, `delivered`, `cancelled` |
| `limit` | `int` | `20` | Sayfa başı kayıt sayısı (1–100) |
| `offset` | `int` | `0` | Atlanacak kayıt sayısı |

**Örnek İstek:**

```bash
GET /api/v1/users/42/orders?status=active&limit=10&offset=0
```

**Örnek Yanıt (`200 OK`):**

```json
[
  {
    "id": 1,
    "status": "active",
    "total_amount": "349.99",
    "user_id": 42,
    "created_at": "2026-07-05T11:00:00Z"
  }
]
```

**Hata Yanıtları:**

| Kod | Durum |
|-----|-------|
| `404 Not Found` | Kullanıcı bulunamadı |
| `422 Unprocessable Entity` | Geçersiz `status` değeri |

## 🧪 Testler

```bash
uv run pytest tests/ -v
```

## 🐳 Docker ile Çalıştırma

### Ön Gereksinim

- [Docker](https://docs.docker.com/get-docker/) yüklü olmalı

### 1. İmajı Oluştur

```bash
docker build -t fastshop-api:latest .
```

### 2. Container'ı Başlat

> ⚠️ **Windows PowerShell kullanıcıları:** `\` satır devam karakteri PowerShell'de çalışmaz. Tek satır kullanın veya `` ` `` (backtick) ile bölün.

**PowerShell (tek satır — önerilen):**
```powershell
docker run -d --name fastshop-api -p 8000:8000 -v fastshop_data:/app/data fastshop-api:latest
```

**PowerShell (backtick ile çok satır):**
```powershell
docker run -d `
  --name fastshop-api `
  -p 8000:8000 `
  -v fastshop_data:/app/data `
  fastshop-api:latest
```

**Linux / macOS / Git Bash (backslash ile):**
```bash
docker run -d \
  --name fastshop-api \
  -p 8000:8000 \
  -v fastshop_data:/app/data \
  fastshop-api:latest
```

### 3. Docker Compose ile (Önerilen)

```bash
# Başlat
docker compose up -d

# Logları izle
docker compose logs -f

# Durdur
docker compose down

# Durdur + veriyi sil
docker compose down -v
```

### Sağlık Durumu

```bash
# Container durumunu kontrol et
docker ps

# HEALTHCHECK sonucunu gör
docker inspect --format='{{.State.Health.Status}}' fastshop-api
```

### İmaj Boyutu

```bash
docker images fastshop-api
```

### Ortam Değişkenleri

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `DATABASE_URL` | `sqlite:///./fastshop.db` | Veritabanı bağlantı adresi |
| `APP_NAME` | `FastShop API` | Uygulama adı |
| `APP_VERSION` | `0.1.0` | Versiyon |

## 🔗 Faydalı URL'ler

| URL | Açıklama |
|-----|----------|
| `http://localhost:8000/` | Sağlık kontrolü |
| `http://localhost:8000/docs` | Swagger UI |
| `http://localhost:8000/redoc` | ReDoc |
