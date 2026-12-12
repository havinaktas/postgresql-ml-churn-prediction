import os
import pandas as pd
from sqlalchemy import create_engine, text


def seed_database():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL ortam değişkeni tanımlı değil.")

    engine = create_engine(db_url)
    csv_path = "/app/data/WA_Fn-UseC_-Telco-Customer-Churn.csv"

    with engine.begin() as conn:
        existing_customers = conn.execute(text("SELECT COUNT(*) FROM customers;")).scalar()
        existing_services = conn.execute(text("SELECT COUNT(*) FROM customer_services;")).scalar()

        if existing_customers > 0 or existing_services > 0:
            print(
                f"Veritabanında zaten kayıt mevcut (customers: {existing_customers}, "
                f"customer_services: {existing_services}). Aktarım atlanıyor."
            )
            return

        df = pd.read_csv(csv_path)

        # tenure=0 olan 11 yeni müşteride TotalCharges boşluk içerdiği için 0.0 atanır
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)
        df["Churn"] = df["Churn"].map({"Yes": 1, "No": 0})

        customers_df = df[["customerID", "gender", "SeniorCitizen", "Partner", "Dependents"]].copy()
        customers_df.columns = ["customer_id", "gender", "senior_citizen", "partner", "dependents"]

        services_df = df[
            ["customerID", "tenure", "InternetService", "Contract", "MonthlyCharges", "TotalCharges", "Churn"]
        ].copy()
        services_df.columns = [
            "customer_id",
            "tenure",
            "internet_service",
            "contract",
            "monthly_charges",
            "total_charges",
            "churn",
        ]

        customers_df.to_sql("customers", con=conn, if_exists="append", index=False, method="multi", chunksize=1000)
        services_df.to_sql("customer_services", con=conn, if_exists="append", index=False, method="multi", chunksize=1000)

        print(f"Atomik aktarım tamamlandı: {len(customers_df)} müşteri ve {len(services_df)} hizmet kaydı eklendi.")


if __name__ == "__main__":
    seed_database()