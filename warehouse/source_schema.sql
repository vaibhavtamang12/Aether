CREATE SCHEMA IF NOT EXISTS source;
CREATE TABLE IF NOT EXISTS source.customers (customer_id TEXT PRIMARY KEY, first_name TEXT, last_name TEXT, email TEXT, phone TEXT, date_of_birth DATE, gender TEXT, country TEXT, state TEXT, city TEXT, signup_date DATE, customer_status TEXT, updated_at TIMESTAMPTZ);
CREATE TABLE IF NOT EXISTS source.products (product_id TEXT PRIMARY KEY, product_name TEXT, category_id TEXT, category_name TEXT, brand TEXT, price NUMERIC(12,2), cost NUMERIC(12,2), inventory_quantity INT, product_status TEXT, created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ);
CREATE INDEX IF NOT EXISTS idx_source_customers_updated_at ON source.customers(updated_at);
CREATE INDEX IF NOT EXISTS idx_source_products_updated_at ON source.products(updated_at);
