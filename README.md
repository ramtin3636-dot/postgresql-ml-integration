# PostgreSQL ve Makine Öğrenmesi Entegrasyonu: Müşteri Kaybı (Churn) Tahmin Sistemi

Bu proje, Veritabanı Yönetim Sistemleri** dersi kapsamında geliştirilmiş; Docker üzerinde çalışan **PostgreSQL 16** veritabanı ile **Python (Scikit-Learn & FastAPI)** tabanlı makine öğrenmesi hattını çift yönlü entegre eden uçtan uca bir veri bilimi uygulamasıdır.

## Sistem Mimarisi ve Özellikler
* **Hibrit Veri Modelleme:** 3NF kurallarına uygun ilişkisel tablolar (`customers`, `customer_metrics`) ile doküman tabanlı yarı yapısal **`JSONB`** (`customers_jsonb`) depolama yapısı bir arada kullanılmıştır.
* **Performans Karşılaştırması:** 2.000 sentetik müşteri kaydı üzerinde yapılan sorgularda ilişkisel `JOIN` sorgusu **105.65 ms**, `JSONB` sorgu + parse işlemi **55.90 ms** sürmüştür.
* **Makine Öğrenmesi Hattı:** Veri ön işleme (`StandardScaler` + `OneHotEncoder`) sonrasında **Logistic Regression** ve **Random Forest** modelleri eğitilmiş; en yüksek başarıyı sağlayan **Random Forest** (%92.00 Accuracy, 0.5556 F1-Score) modelinin ürettiği 400 tahmin sonucu tekrar PostgreSQL içindeki `model_predictions` tablosuna yazılmıştır.
* **REST API Sunumu:** FastAPI üzerinden canlı tahmin sonuçları JSON formatında sunulmaktadır.

## Proje Dosyaları
* `docker-compose.yml` — PostgreSQL 16 konteyner yapılandırması
* `schema.sql` — İlişkisel, JSONB ve tahmin sonuç tablolarının DDL tanımları
* `1_seed_database.py` — 2.000 müşteri kaydının üretilmesi, veritabanına aktarımı ve JOIN vs. JSONB hız testi
* `2_ml_pipeline.py` — Veritabanından veri çekme, model eğitimi/karşılaştırması ve tahminlerin DB'ye geri yazılması
* `3_api_server.py` — Tahmin sonuçlarını sunan FastAPI servisi
* `requirements.txt` — Gerekli Python kütüphaneleri

## Kurulum ve Çalıştırma

1. **Veritabanını Başlatın:**
   ```bash
   docker-compose up -d
