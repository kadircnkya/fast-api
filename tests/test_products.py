"""
Ürün endpoint'leri için entegrasyon testleri.

Kapsam:
    - GET  /api/v1/products       → liste + sayfalama
    - POST /api/v1/products       → oluşturma + 409 slug çakışması
    - GET  /api/v1/products/{id}  → tekil getirme + 404
    - PUT  /api/v1/products/{id}  → güncelleme + 404 + 409
    - DELETE /api/v1/products/{id}→ silme + 404
"""

import pytest
from fastapi.testclient import TestClient


# ── Yardımcı sabitler ───────────────────────────────────────────────────────

BASE_URL = "/api/v1/products"
CAT_URL = "/api/v1/categories"

URUN_IPHONE = {
    "name": "iPhone 15 Pro",
    "slug": "iphone-15-pro",
    "description": "Apple'ın amiral gemisi akıllı telefonu.",
    "price": "49999.99",
    "stock_quantity": 10,
}

URUN_MACBOOK = {
    "name": "MacBook Air M3",
    "slug": "macbook-air-m3",
    "price": "89999.00",
    "stock_quantity": 5,
}


# ── Liste Endpoint Testleri ─────────────────────────────────────────────────


def test_urunleri_listele_bos_db(client: TestClient):
    """Veritabanı boşken liste endpoint'i boş liste döner."""
    response = client.get(BASE_URL)
    assert response.status_code == 200
    assert response.json() == []


def test_urunleri_listele_veri_var(client: TestClient):
    """Oluşturulan ürünler listede görünür."""
    client.post(BASE_URL, json=URUN_IPHONE)
    client.post(BASE_URL, json=URUN_MACBOOK)

    response = client.get(BASE_URL)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_urunleri_listele_sayfalama(client: TestClient):
    """limit ve offset query param'ları doğru çalışır."""
    for i in range(5):
        client.post(
            BASE_URL,
            json={"name": f"Ürün {i}", "slug": f"urun-{i}", "price": "100.00"},
        )

    r = client.get(BASE_URL, params={"limit": 2, "offset": 0})
    assert len(r.json()) == 2

    r = client.get(BASE_URL, params={"limit": 10, "offset": 4})
    assert len(r.json()) == 1


# ── Oluşturma Endpoint Testleri ─────────────────────────────────────────────


def test_urun_olustur_basarili(client: TestClient):
    """Geçerli veriyle ürün 201 kodu ve doğru alanlarla oluşturulur."""
    response = client.post(BASE_URL, json=URUN_IPHONE)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "iPhone 15 Pro"
    assert data["slug"] == "iphone-15-pro"
    assert "id" in data
    assert "created_at" in data
    assert data["stock_quantity"] == 10


def test_urun_olustur_kategori_ile(client: TestClient):
    """category_id ile ürün oluşturulabilir."""
    cat = client.post(CAT_URL, json={"name": "Elektronik", "slug": "elektronik"}).json()
    payload = {**URUN_IPHONE, "category_id": cat["id"]}
    response = client.post(BASE_URL, json=payload)
    assert response.status_code == 201
    assert response.json()["category_id"] == cat["id"]


def test_urun_olustur_slug_cakismasi(client: TestClient):
    """Aynı slug ile iki ürün oluşturmak 409 döner."""
    client.post(BASE_URL, json=URUN_IPHONE)
    response = client.post(BASE_URL, json=URUN_IPHONE)
    assert response.status_code == 409


def test_urun_olustur_gecersiz_slug(client: TestClient):
    """Büyük harf içeren slug 422 döner."""
    payload = {**URUN_IPHONE, "slug": "iPhone-15-Pro"}
    response = client.post(BASE_URL, json=payload)
    assert response.status_code == 422


def test_urun_olustur_negatif_fiyat(client: TestClient):
    """Negatif fiyat 422 döner."""
    payload = {**URUN_IPHONE, "slug": "test-urun", "price": "-100.00"}
    response = client.post(BASE_URL, json=payload)
    assert response.status_code == 422


def test_urun_olustur_negatif_stok(client: TestClient):
    """Negatif stok miktarı 422 döner."""
    payload = {**URUN_IPHONE, "slug": "test-stok", "stock_quantity": -5}
    response = client.post(BASE_URL, json=payload)
    assert response.status_code == 422


# ── Tekil Getirme Endpoint Testleri ─────────────────────────────────────────


def test_urun_getir_mevcut(client: TestClient):
    """Var olan ID ile ürün 200 + doğru veri döner."""
    created = client.post(BASE_URL, json=URUN_IPHONE).json()
    response = client.get(f"{BASE_URL}/{created['id']}")
    assert response.status_code == 200
    assert response.json()["slug"] == "iphone-15-pro"


def test_urun_getir_bulunamadi(client: TestClient):
    """Olmayan ID için 404 döner."""
    response = client.get(f"{BASE_URL}/9999")
    assert response.status_code == 404


# ── Güncelleme Endpoint Testleri ─────────────────────────────────────────────


def test_urun_guncelle_basarili(client: TestClient):
    """Kısmi güncelleme doğru çalışır, güncellenmemiş alanlar korunur."""
    created = client.post(BASE_URL, json=URUN_IPHONE).json()
    response = client.put(
        f"{BASE_URL}/{created['id']}",
        json={"price": "45999.99", "stock_quantity": 20},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["price"] == "45999.99"
    assert data["stock_quantity"] == 20
    # Diğer alanlar değişmemeli
    assert data["slug"] == "iphone-15-pro"
    assert data["name"] == "iPhone 15 Pro"


def test_urun_guncelle_slug_cakismasi(client: TestClient):
    """Başka ürünün slug'ına güncelleme yapmak 409 döner."""
    urun1 = client.post(BASE_URL, json=URUN_IPHONE).json()
    client.post(BASE_URL, json=URUN_MACBOOK)

    response = client.put(
        f"{BASE_URL}/{urun1['id']}",
        json={"slug": "macbook-air-m3"},
    )
    assert response.status_code == 409


def test_urun_guncelle_bulunamadi(client: TestClient):
    """Olmayan ID'yi güncellemek 404 döner."""
    response = client.put(f"{BASE_URL}/9999", json={"name": "Yeni Ad"})
    assert response.status_code == 404


# ── Silme Endpoint Testleri ──────────────────────────────────────────────────


def test_urun_sil_basarili(client: TestClient):
    """Var olan ürün 204 ile silinir ve ardından 404 döner."""
    created = client.post(BASE_URL, json=URUN_IPHONE).json()

    delete_resp = client.delete(f"{BASE_URL}/{created['id']}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"{BASE_URL}/{created['id']}")
    assert get_resp.status_code == 404


def test_urun_sil_bulunamadi(client: TestClient):
    """Olmayan ID'yi silmek 404 döner."""
    response = client.delete(f"{BASE_URL}/9999")
    assert response.status_code == 404
