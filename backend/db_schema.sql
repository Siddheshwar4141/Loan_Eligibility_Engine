CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(255) NOT NULL,
    monthly_income NUMERIC NOT NULL,
    credit_score INTEGER NOT NULL,
    employment_status VARCHAR(64) NOT NULL,
    age INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS loan_products (
    id SERIAL PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    provider_name VARCHAR(255) NOT NULL,
    interest_rate NUMERIC NOT NULL,
    min_monthly_income NUMERIC NOT NULL,
    min_credit_score INTEGER NOT NULL,
    min_age INTEGER,
    max_age INTEGER
);

CREATE TABLE IF NOT EXISTS matches (
    id SERIAL PRIMARY KEY,
    user_id_fk INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    loan_product_id_fk INTEGER NOT NULL REFERENCES loan_products(id) ON DELETE CASCADE,
    match_score NUMERIC NOT NULL DEFAULT 0
);
