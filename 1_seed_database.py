import numpy as np
import json
from sqlalchemy import create_engine, text

DB_URL = "postgresql://admin:admin123@localhost:5432/churn_db"
engine = create_engine(DB_URL)

def seed_data(n_rows=2000):
    np.random.seed(42)
    contracts = np.random.choice(['Month-to-month', 'One year', 'Two year'], n_rows, p=[0.55, 0.25, 0.20])
    age = np.random.randint(18, 75, n_rows)
    tenure = np.random.randint(1, 72, n_rows)
    monthly = np.round(np.random.uniform(20.0, 120.0, n_rows), 2)
    total = np.round(monthly * tenure, 2)
    calls = np.random.poisson(1.5, n_rows)

    risk_score = (contracts == 'Month-to-month').astype(int) * 0.4 + (calls > 2).astype(int) * 0.35 - (tenure / 100)
    churned = (risk_score + np.random.normal(0, 0.2, n_rows) > 0.35).astype(int)

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE model_predictions, customer_metrics, customers, customers_jsonb RESTART IDENTITY CASCADE;"))
        for i in range(n_rows):
            res = conn.execute(
                text("INSERT INTO customers (age, tenure_months, contract_type) VALUES (:a, :t, :c) RETURNING customer_id"),
                {"a": int(age[i]), "t": int(tenure[i]), "c": contracts[i]}
            )
            cid = res.scalar()

            conn.execute(
                text("""INSERT INTO customer_metrics (customer_id, monthly_charges, total_charges, support_calls, churned)
                        VALUES (:cid, :m, :tot, :calls, :ch)"""),
                {"cid": cid, "m": float(monthly[i]), "tot": float(total[i]), "calls": int(calls[i]), "ch": int(churned[i])}
            )

            json_obj = {
                "customer_id": cid, "age": int(age[i]), "tenure_months": int(tenure[i]),
                "contract_type": contracts[i], "monthly_charges": float(monthly[i]),
                "total_charges": float(total[i]), "support_calls": int(calls[i]), "churned": int(churned[i])
            }
            conn.execute(
                text("INSERT INTO customers_jsonb (customer_data) VALUES (:jdata)"),
                {"jdata": json.dumps(json_obj)}
            )
    print(f"{n_rows} kayıt başarıyla PostgreSQL (İlişkisel + JSONB) tablolarına aktarıldı.")

if __name__ == "__main__":
    seed_data()
