import os
import time
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix


def run_ml_pipeline():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL ortam değişkeni tanımlı değil.")

    engine = create_engine(db_url)

    # 1. ADIM: Veriyi doğrudan PostgreSQL üzerinden SQL JOIN ile çekme
    query = """
        SELECT 
            c.customer_id,
            c.gender,
            c.senior_citizen,
            c.partner,
            c.dependents,
            s.tenure,
            s.internet_service,
            s.contract,
            s.monthly_charges,
            s.total_charges,
            s.churn
        FROM customers c
        INNER JOIN customer_services s ON c.customer_id = s.customer_id
        ORDER BY c.customer_id;
    """

    start_db_time = time.perf_counter()
    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)
    db_duration_ms = (time.perf_counter() - start_db_time) * 1000

    print(f"\n[1/4] PostgreSQL SQL JOIN ile {len(df)} kayıt {db_duration_ms:.2f} ms içinde çekildi.")

    # 2. ADIM: Özellik (X) ve Hedef (y) ayrımı + Veri Ön İşleme
    X = df.drop(columns=["customer_id", "churn"])
    y = df["churn"]
    customer_ids = df["customer_id"]

    categorical_cols = ["gender", "partner", "dependents", "internet_service", "contract"]
    numerical_cols = ["senior_citizen", "tenure", "monthly_charges", "total_charges"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numerical_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
        ]
    )

    X_train, X_test, y_train, y_test, _, id_test = train_test_split(
        X, y, customer_ids, test_size=0.20, random_state=42, stratify=y
    )

    # 3. ADIM: Makine Öğrenmesi Modeli (Random Forest) ve Eğitim
    model_version = "RandomForest_v1.0"
    clf_pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=150,
                    max_depth=10,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )

    start_train_time = time.perf_counter()
    clf_pipeline.fit(X_train, y_train)
    train_duration_ms = (time.perf_counter() - start_train_time) * 1000

    y_pred = clf_pipeline.predict(X_test)
    y_proba = clf_pipeline.predict_proba(X_test)[:, 1]

    # Performans Metrikleri
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    print(f"[2/4] Model ({model_version}) {train_duration_ms:.2f} ms içinde eğitildi.")
    print("\n--- MODEL PERFORMANS METRİKLERİ (Test Seti: 1409 Müşteri) ---")
    print(f"Accuracy  : {acc:.4f}")
    print(f"Precision : {prec:.4f}")
    print(f"Recall    : {rec:.4f}")
    print(f"F1-Score  : {f1:.4f}")
    print(f"Confusion Matrix:\n{cm}")

    # 4. ADIM: Model Çıktılarını Tekrar PostgreSQL'e Kaydetme (İki Yönlü Veri Akışı)
    predictions_df = pd.DataFrame(
        {
            "customer_id": id_test.values,
            "predicted_churn": y_pred,
            "churn_probability": y_proba.round(4),
            "model_version": model_version,
        }
    )

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE churn_predictions RESTART IDENTITY;"))
        predictions_df.to_sql(
            "churn_predictions",
            con=conn,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=1000,
        )

    print(f"\n[3/4] {len(predictions_df)} adet tahmin sonucu PostgreSQL 'churn_predictions' tablosuna kaydedildi.")

    # Veritabanına yazılan sonuçların tekrar okunup sistem üzerinde gösterilmesi
    verify_query = """
        SELECT 
            p.prediction_id,
            p.customer_id,
            s.contract,
            s.monthly_charges,
            s.churn AS gercek_durum,
            p.predicted_churn AS tahmin,
            p.churn_probability AS kayip_olasiligi
        FROM churn_predictions p
        INNER JOIN customer_services s ON p.customer_id = s.customer_id
        ORDER BY p.churn_probability DESC
        LIMIT 5;
    """

    with engine.connect() as conn:
        sample_results = pd.read_sql(text(verify_query), conn)

    print("\n[4/4] Veritabanından Okunan En Yüksek Kayıp Riskli İlk 5 Müşteri:")
    print(sample_results.to_string(index=False))


if __name__ == "__main__":
    run_ml_pipeline()