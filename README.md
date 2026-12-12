# PostgreSQL ve Makine Öğrenmesi Entegrasyonu: Müşteri Kayıp (Churn) Sınıflandırma

Bu proje, ilişkisel bir veritabanı yönetim sistemi (**PostgreSQL 16**) ile makine öğrenmesi tabanlı bir sınıflandırma modelinin (**Scikit-Learn Random Forest**) Docker konteynerleri üzerinde **iki yönlü veri akışı** ile entegre çalışmasını göstermektedir.

## Sistem Mimarisi ve Bileşenler

Sistem, tek bir ana makine (Single Host) üzerinde Docker Compose ile orkestre edilen iki izole servisten oluşur:
1. **`churn_postgres` (PostgreSQL 16 Alpine):** 3. Normal Form (3NF) yapısında tasarlanmış `customers`, `customer_services` ve `churn_predictions` tablolarını barındırır.
2. **`churn_ml_worker` (Python 3.12 Slim):** CSV veri setini atomik transaction ile veritabanına aktarır (`seed.py`), SQL `INNER JOIN` sorgusuyla veriyi çeker, ön işleme ve model eğitimini gerçekleştirir ve tahmin sonuçlarını tekrar PostgreSQL'e yazar (`main.py`).

## Klasör Yapısı

```text
musteri-siniflandirma-ml/
├── data/
│   └── WA_Fn-UseC_-Telco-Customer-Churn.csv
├── src/
│   ├── seed.py
│   └── main.py
├── init.sql
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md