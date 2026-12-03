import time
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

DB_URL = "postgresql://admin:admin123@localhost:5432/churn_db"
engine = create_engine(DB_URL)

t0 = time.perf_counter()
sql_relational = """
    SELECT c.customer_id, c.age, c.tenure_months, c.contract_type,
           m.monthly_charges, m.total_charges, m.support_calls, m.churned
    FROM customers c
    JOIN customer_metrics m ON c.customer_id = m.customer_id;
"""
df_rel = pd.read_sql(sql_relational, engine)
rel_time_ms = (time.perf_counter() - t0) * 1000

t1 = time.perf_counter()
df_json_raw = pd.read_sql("SELECT customer_data FROM customers_jsonb;", engine)
df_json = pd.json_normalize(df_json_raw['customer_data'])
json_time_ms = (time.perf_counter() - t1) * 1000

print("--- VERİ YAPISI SÜRE KARŞILAŞTIRMASI ---")
print(f"İlişkisel JOIN Sorgu Süresi : {rel_time_ms:.2f} ms")
print(f"JSONB Sorgu + Parse Süresi : {json_time_ms:.2f} ms\n")

X = df_rel.drop(columns=['customer_id', 'churned'])
y = df_rel['churned']
customer_ids = df_rel['customer_id']

num_cols = ['age', 'tenure_months', 'monthly_charges', 'total_charges', 'support_calls']
cat_cols = ['contract_type']

preprocessor = ColumnTransformer([
    ('num', StandardScaler(), num_cols),
    ('cat', OneHotEncoder(drop='first'), cat_cols)
])

X_train, X_test, y_train, y_test, id_train, id_test = train_test_split(
    X, y, customer_ids, test_size=0.2, random_state=42
)

models = {
    "LogisticRegression": LogisticRegression(max_iter=500),
    "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42)
}

print("--- MODEL PERFORMANS METRİKLERİ ---")
best_pipeline = None
best_f1 = -1
best_name = ""

for name, clf in models.items():
    pipe = Pipeline([('prep', preprocessor), ('clf', clf)])
    pipe.fit(X_train, y_train)
    preds = pipe.predict(X_test)

    acc = accuracy_score(y_test, preds)
    prec = precision_score(y_test, preds)
    rec = recall_score(y_test, preds)
    f1 = f1_score(y_test, preds)
    print(f"[{name}] Accuracy: {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | F1-Score: {f1:.4f}")

    if f1 > best_f1:
        best_f1 = f1
        best_pipeline = pipe
        best_name = name

test_preds = best_pipeline.predict(X_test)
test_probs = best_pipeline.predict_proba(X_test)[:, 1]

results_df = pd.DataFrame({
    'customer_id': id_test.values,
    'model_name': best_name,
    'predicted_churn': test_preds,
    'churn_probability': test_probs.round(4)
})

with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE model_predictions RESTART IDENTITY;"))

results_df.to_sql('model_predictions', engine, if_exists='append', index=False)
print(f"\nEn iyi model ({best_name}) ile üretilen {len(results_df)} tahmin 'model_predictions' tablosuna kaydedildi.")
