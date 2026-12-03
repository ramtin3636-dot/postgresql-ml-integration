CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    age INT NOT NULL,
    tenure_months INT NOT NULL,
    contract_type VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE customer_metrics (
    metric_id SERIAL PRIMARY KEY,
    customer_id INT UNIQUE REFERENCES customers(customer_id) ON DELETE CASCADE,
    monthly_charges NUMERIC(10, 2) NOT NULL,
    total_charges NUMERIC(10, 2) NOT NULL,
    support_calls INT DEFAULT 0,
    churned INT NOT NULL
);

CREATE TABLE customers_jsonb (
    id SERIAL PRIMARY KEY,
    customer_data JSONB NOT NULL
);

CREATE TABLE model_predictions (
    prediction_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id) ON DELETE CASCADE,
    model_name VARCHAR(50) NOT NULL,
    predicted_churn INT NOT NULL,
    churn_probability NUMERIC(5, 4) NOT NULL,
    predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_contract ON customers(contract_type);
CREATE INDEX idx_predictions_customer ON model_predictions(customer_id);
CREATE INDEX idx_jsonb_data ON customers_jsonb USING GIN (customer_data);
