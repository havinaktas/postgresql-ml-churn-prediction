CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    gender VARCHAR(10),
    senior_citizen INT,
    partner VARCHAR(5),
    dependents VARCHAR(5)
);

CREATE TABLE IF NOT EXISTS customer_services (
    service_id SERIAL PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    tenure INT NOT NULL,
    internet_service VARCHAR(30),
    contract VARCHAR(30),
    monthly_charges NUMERIC(10, 2),
    total_charges NUMERIC(10, 2),
    churn INT
);

CREATE TABLE IF NOT EXISTS churn_predictions (
    prediction_id SERIAL PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    predicted_churn INT NOT NULL,
    churn_probability NUMERIC(5, 4),
    model_version VARCHAR(50),
    predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_services_customer_id ON customer_services(customer_id);
CREATE INDEX IF NOT EXISTS idx_predictions_customer_id ON churn_predictions(customer_id);