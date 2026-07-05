# ─── Stage 1: Builder ───────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

# uv'yi resmi distroless imajından kopyala (pip kurmaya gerek yok)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Bağımlılık dosyalarını kopyala ve sanal ortamı oluştur
COPY pyproject.toml uv.lock ./

# Proje bağımlılıklarını kur (geliştirme bağımlılıkları hariç)
RUN uv sync --frozen --no-dev --no-install-project

# ─── Stage 2: Runtime ───────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

# Güvenlik: non-root kullanıcı oluştur
RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --shell /bin/bash --create-home appuser

WORKDIR /app

# Builder'dan sanal ortamı al
COPY --from=builder /app/.venv /app/.venv

# Uygulama kodunu kopyala
COPY --chown=appuser:appgroup app/ ./app/

# SQLite veritabanı için kalıcı veri dizini oluştur (volume mount noktası)
RUN mkdir -p /app/data && chown appuser:appgroup /app/data

# Virtual env'i PATH'e ekle
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_URL="sqlite:////app/data/fastshop.db" \
    PORT=8000

# Non-root kullanıcıya geç
USER appuser

EXPOSE 8000

# Sağlık kontrolü: root endpoint'ini kontrol et
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')" || exit 1

# Üretim sunucusu (--reload olmadan)
CMD ["python", "-m", "uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1"]
