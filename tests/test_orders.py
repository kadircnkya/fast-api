"""
GET /api/v1/users/{user_id}/orders endpoint'i için entegrasyon testleri.

Kapsam:
    - Kullanıcı bulunamazsa 404
    - Siparişsiz kullanıcı → boş liste (404 değil)
    - Tüm siparişleri listele
    - status filtresi ile listele
    - Sayfalama (limit / offset)
"""

from fastapi.testclient import TestClient

from app.models.order import OrderStatus


# ── Yardımcı Fonksiyonlar ───────────────────────────────────────────────────

USERS_URL = "/api/v1/users"


def _kullanici_olustur(client: TestClient, username: str) -> dict:
    """Test için doğrudan DB'ye kullanıcı ekler (users POST endpoint'i yoksa session ile)."""
    # Siparişler router'ı kullanıcıyı session üzerinden oluşturmaz.
    # conftest'teki session fixture'ı üzerinden User nesnesi ekliyoruz.
    # Bunun yerine burada bir POST /users endpoint'i simüle edelim:
    # Gerçek testte session fixture'ını kullanacağız.
    pass


def _siparis_olustur(session, user_id: int, status: OrderStatus, amount: str = "100.00"):
    """Test veritabanına doğrudan sipariş ekler."""
    from app.models.order import Order
    from decimal import Decimal

    order = Order(user_id=user_id, status=status, total_amount=Decimal(amount))
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


def _kullanici_db_ekle(session, username: str):
    """Test veritabanına doğrudan kullanıcı ekler."""
    from app.models.user import User

    user = User(username=username)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


# ── 404 Testleri ────────────────────────────────────────────────────────────


def test_olmayan_kullanici_siparis_listesi_404(client: TestClient):
    """Var olmayan kullanıcının siparişlerini istemek 404 döner."""
    response = client.get(f"{USERS_URL}/9999/orders")
    assert response.status_code == 404


# ── Boş Liste Testi ─────────────────────────────────────────────────────────


def test_siparisiz_kullanici_bos_liste(client: TestClient, session):
    """Siparişi olmayan kullanıcı için boş liste döner (404 değil)."""
    user = _kullanici_db_ekle(session, "ahmet")
    response = client.get(f"{USERS_URL}/{user.id}/orders")
    assert response.status_code == 200
    assert response.json() == []


# ── Liste Testleri ───────────────────────────────────────────────────────────


def test_tum_siparisleri_listele(client: TestClient, session):
    """Kullanıcıya ait tüm siparişler listelenir."""
    user = _kullanici_db_ekle(session, "mehmet")
    _siparis_olustur(session, user.id, OrderStatus.active)
    _siparis_olustur(session, user.id, OrderStatus.pending)
    _siparis_olustur(session, user.id, OrderStatus.delivered)

    response = client.get(f"{USERS_URL}/{user.id}/orders")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_baska_kullanicinin_siparisleri_gelmez(client: TestClient, session):
    """Bir kullanıcının siparişleri başka kullanıcının listesinde görünmez."""
    user1 = _kullanici_db_ekle(session, "user1")
    user2 = _kullanici_db_ekle(session, "user2")

    _siparis_olustur(session, user1.id, OrderStatus.active)
    _siparis_olustur(session, user1.id, OrderStatus.pending)
    _siparis_olustur(session, user2.id, OrderStatus.active)

    response = client.get(f"{USERS_URL}/{user1.id}/orders")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(o["user_id"] == user1.id for o in data)


# ── Status Filtre Testleri ───────────────────────────────────────────────────


def test_status_filtresi_active(client: TestClient, session):
    """status=active filtresi yalnızca aktif siparişleri döner."""
    user = _kullanici_db_ekle(session, "ayse")
    _siparis_olustur(session, user.id, OrderStatus.active, "200.00")
    _siparis_olustur(session, user.id, OrderStatus.active, "350.00")
    _siparis_olustur(session, user.id, OrderStatus.pending, "150.00")
    _siparis_olustur(session, user.id, OrderStatus.cancelled, "50.00")

    response = client.get(f"{USERS_URL}/{user.id}/orders", params={"status": "active"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(o["status"] == "active" for o in data)


def test_status_filtresi_pending(client: TestClient, session):
    """status=pending filtresi yalnızca bekleyen siparişleri döner."""
    user = _kullanici_db_ekle(session, "fatma")
    _siparis_olustur(session, user.id, OrderStatus.pending)
    _siparis_olustur(session, user.id, OrderStatus.active)

    response = client.get(f"{USERS_URL}/{user.id}/orders", params={"status": "pending"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "pending"


def test_status_filtresi_eslesme_yok_bos_liste(client: TestClient, session):
    """Eşleşen sipariş yoksa boş liste döner."""
    user = _kullanici_db_ekle(session, "zeynep")
    _siparis_olustur(session, user.id, OrderStatus.pending)

    response = client.get(f"{USERS_URL}/{user.id}/orders", params={"status": "delivered"})
    assert response.status_code == 200
    assert response.json() == []


def test_gecersiz_status_degeri_422(client: TestClient, session):
    """Geçersiz status değeri 422 döner."""
    user = _kullanici_db_ekle(session, "can")

    response = client.get(f"{USERS_URL}/{user.id}/orders", params={"status": "gecersiz"})
    assert response.status_code == 422


# ── Sayfalama Testleri ───────────────────────────────────────────────────────


def test_sayfalama_limit(client: TestClient, session):
    """limit parametresi dönen kayıt sayısını sınırlar."""
    user = _kullanici_db_ekle(session, "ali")
    for i in range(5):
        _siparis_olustur(session, user.id, OrderStatus.active, f"{(i + 1) * 100}.00")

    response = client.get(f"{USERS_URL}/{user.id}/orders", params={"limit": 3})
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_sayfalama_offset(client: TestClient, session):
    """offset parametresi kayıt atlamayı sağlar."""
    user = _kullanici_db_ekle(session, "veli")
    for i in range(4):
        _siparis_olustur(session, user.id, OrderStatus.pending, f"{(i + 1) * 50}.00")

    # Son 2 sipariş
    response = client.get(f"{USERS_URL}/{user.id}/orders", params={"limit": 10, "offset": 2})
    assert response.status_code == 200
    assert len(response.json()) == 2


# ── Response Schema Testleri ─────────────────────────────────────────────────


def test_siparis_response_alanlari(client: TestClient, session):
    """Dönen sipariş nesnesi gerekli tüm alanları içerir."""
    user = _kullanici_db_ekle(session, "hasan")
    _siparis_olustur(session, user.id, OrderStatus.shipped, "999.99")

    response = client.get(f"{USERS_URL}/{user.id}/orders")
    assert response.status_code == 200
    siparis = response.json()[0]

    assert "id" in siparis
    assert "status" in siparis
    assert "total_amount" in siparis
    assert "user_id" in siparis
    assert "created_at" in siparis
    assert siparis["status"] == "shipped"
    assert siparis["user_id"] == user.id
