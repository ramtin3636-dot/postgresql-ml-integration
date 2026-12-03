from fastapi import FastAPI
import pandas as pd
from sqlalchemy import create_engine

app = FastAPI(title="Veritabanı & ML Entegrasyon Sistemi")
DB_URL = "postgresql://admin:admin123@localhost:5432/churn_db"
engine = create_engine(DB_URL)

@app.get("/predictions")
def get_predictions(limit: int = 20):
    query = f"""
        SELECT p.prediction_id, c.customer_id, c.contract_type, m.monthly_charges,
               m.churned AS actual_churn, p.predicted_churn, p.churn_probability, p.model_name
        FROM model_predictions p
        JOIN customers c ON p.customer_id = c.customer_id
        JOIN customer_metrics m ON c.customer_id = m.customer_id
        ORDER BY p.churn_probability DESC
        LIMIT {limit};
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")
