# Yeni Endpoint Ekle

Bana sorman gerekenler:
1. Hangi kaynak? (products, categories, users vb.)
2. HTTP metodu? (GET, POST, PUT, DELETE, PATCH)
3. URL pattern? (/api/v1/...)
4. Request body schema? (alanlar ve tipler)
5. Response schema?
6. İş kuralları? (validation, hata durumları)

Bu soruların hepsine cevap aldıktan sonra:
- Schema'yı app/schemas/ altına ekle
- Endpoint'i ilgili router'a ekle
- Test'i tests/ altına ekle
- README'de endpoint'i dokümante et

Her şeyi proje konvansiyonuna uygun yap (copilot-instructions.md'ye bak).
Bitirdiğinde test'leri çalıştır, hepsi PASS olsun.