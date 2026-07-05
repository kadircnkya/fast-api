"""
Kategori endpoint'leri için entegrasyon testleri.

Kapsam:
    - GET  /api/v1/categories       → liste + sayfalama
    - POST /api/v1/categories       → oluşturma + 409 slug çakışması
    - GET  /api/v1/categories/{id}  → tekil getirme + 404
    - PUT  /api/v1/categories/{id}  → güncelleme + 404 + 409
    - DELETE /api/v1/categories/{id}→ silme + 404
"""

import pytest
from fastapi.testclient import TestClient


# ── Yardımcı sabitler ───────────────────────────────────────────────────────

BASE_URL = "/api/v1/categories"

KATEGORI_ELEKTRONIK = {"name": "Elektronik", "slug": "elektronik"}
KATEGORI_GIYIM = {"name": "Giyim", "slug": "giyim"}


# ── Liste Endpoint Testleri ─────────────────────────────────────────────────


def test_kategorileri_listele_bos_db(client: TestClient):
    """Veritabanı boşken liste endpoint'i boş liste döner."""
    response = client.get(BASE_URL)
    assert response.status_code == 200
    assert response.json() == []


def test_kategorileri_listele_veri_var(client: TestClient):
    """Oluşturulan kategoriler listede görünür."""
    client.post(BASE_URL, json=KATEGORI_ELEKTRONIK)
    client.post(BASE_URL, json=KATEGORI_GIYIM)

    response = client.get(BASE_URL)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_kategorileri_listele_sayfalama(client: TestClient):
    """limit ve offset query param'ları doğru çalışır."""
    for i in range(5):
        client.post(BASE_URL, json={"name": f"Kategori {i}", "slug": f"kategori-{i}"})

    # İlk 2 kayıt
    r = client.get(BASE_URL, params={"limit": 2, "offset": 0})
    assert len(r.json()) == 2

    # 3. kayıttan itibaren
    r = client.get(BASE_URL, params={"limit": 10, "offset": 3})
    assert len(r.json()) == 2


# ── Oluşturma Endpoint Testleri ─────────────────────────────────────────────


def test_kategori_olustur_basarili(client: TestClient):
    """Geçerli veriyle kategori 201 kodu ve doğru alanlarla oluşturulur."""
    response = client.post(BASE_URL, json=KATEGORI_ELEKTRONIK)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Elektronik"
    assert data["slug"] == "elektronik"
    assert "id" in data
    assert "created_at" in data


def test_kategori_olustur_slug_cakismasi(client: TestClient):
    """Aynı slug ile iki kategori oluşturmak 409 döner."""
    client.post(BASE_URL, json=KATEGORI_ELEKTRONIK)
    response = client.post(BASE_URL, json=KATEGORI_ELEKTRONIK)
    assert response.status_code == 409


def test_kategori_olustur_gecersiz_slug(client: TestClient):
    """Büyük harf veya boşluk içeren slug 422 döner."""
    response = client.post(BASE_URL, json={"name": "Test", "slug": "Gecersiz Slug!"})
    assert response.status_code == 422


# ── Tekil Getirme Endpoint Testleri ─────────────────────────────────────────


def test_kategori_getir_mevcut(client: TestClient):
    """Var olan ID ile kategori 200 + doğru veri döner."""
    created = client.post(BASE_URL, json=KATEGORI_ELEKTRONIK).json()
    response = client.get(f"{BASE_URL}/{created['id']}")
    assert response.status_code == 200
    assert response.json()["slug"] == "elektronik"


def test_kategori_getir_bulunamadi(client: TestClient):
    """Olmayan ID için 404 döner."""
    response = client.get(f"{BASE_URL}/9999")
    assert response.status_code == 404


# ── Güncelleme Endpoint Testleri ─────────────────────────────────────────────


def test_kategori_guncelle_basarili(client: TestClient):
    """Kısmi güncelleme (PATCH benzeri PUT) doğru çalışır."""
    created = client.post(BASE_URL, json=KATEGORI_ELEKTRONIK).json()
    response = client.put(
        f"{BASE_URL}/{created['id']}",
        json={"name": "Elektronik & Teknoloji"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Elektronik & Teknoloji"
    # Slug değişmemeli
    assert response.json()["slug"] == "elektronik"


def test_kategori_guncelle_slug_cakismasi(client: TestClient):
    """Başka kategorinin slug'ına güncelleme yapmak 409 döner."""
    cat1 = client.post(BASE_URL, json=KATEGORI_ELEKTRONIK).json()
    client.post(BASE_URL, json=KATEGORI_GIYIM)

    response = client.put(
        f"{BASE_URL}/{cat1['id']}",
        json={"slug": "giyim"},  # giyim zaten kullanılıyor
    )
    assert response.status_code == 409


def test_kategori_guncelle_bulunamadi(client: TestClient):
    """Olmayan ID'yi güncellemek 404 döner."""
    response = client.put(f"{BASE_URL}/9999", json={"name": "Yeni Ad"})
    assert response.status_code == 404


# ── Silme Endpoint Testleri ──────────────────────────────────────────────────


def test_kategori_sil_basarili(client: TestClient):
    """Var olan kategori 204 ile silinir ve ardından 404 döner."""
    created = client.post(BASE_URL, json=KATEGORI_ELEKTRONIK).json()

    delete_resp = client.delete(f"{BASE_URL}/{created['id']}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"{BASE_URL}/{created['id']}")
    assert get_resp.status_code == 404


def test_kategori_sil_bulunamadi(client: TestClient):
    """Olmayan ID'yi silmek 404 döner."""
    response = client.delete(f"{BASE_URL}/9999")
    assert response.status_code == 404
