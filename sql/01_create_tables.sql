-- PostgreSQL 14+. Запускать в отдельной учебной базе.
-- Скрипт намеренно не удаляет существующие схемы.
BEGIN;
CREATE SCHEMA hw01_raw;
CREATE SCHEMA hw01;

CREATE TABLE hw01_raw.customers (
    source_row bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id text, first_name text, last_name text, gender text,
    dob text, job_title text, job_industry_category text,
    wealth_segment text, deceased_indicator text, owns_car text,
    address text, postcode text, state text, country text,
    property_valuation text
);
CREATE TABLE hw01_raw.products (
    source_row bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id text, brand text, product_line text,
    product_class text, product_size text,
    list_price text, standard_cost text
);
CREATE TABLE hw01_raw.orders (
    source_row bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id text, customer_id text, order_date text,
    online_order text, order_status text
);
CREATE TABLE hw01_raw.order_items (
    source_row bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_item_id text, order_id text, product_id text, quantity text,
    item_list_price_at_sale text, item_standard_cost_at_sale text
);

-- PK/FK добавляются в 03_load_and_keys.sql после дедубликации.
CREATE TABLE hw01.customers (
    customer_id bigint NOT NULL,
    first_name text NOT NULL,
    last_name text NOT NULL,
    gender text,
    dob date,
    job_title text,
    job_industry_category text,
    wealth_segment text,
    deceased_indicator boolean NOT NULL,
    owns_car boolean NOT NULL,
    address text,
    postcode text,
    state text,
    country text,
    property_valuation numeric(7,2)
        CHECK (property_valuation >= 0)
);
CREATE TABLE hw01.products (
    product_id bigint NOT NULL,
    brand text NOT NULL,
    product_line text NOT NULL,
    product_class text NOT NULL,
    product_size text,
    list_price numeric(12,2) NOT NULL CHECK (list_price >= 0),
    standard_cost numeric(12,2) NOT NULL CHECK (standard_cost >= 0)
);
CREATE TABLE hw01.orders (
    order_id bigint NOT NULL,
    customer_id bigint NOT NULL,
    order_date timestamp without time zone NOT NULL,
    online_order boolean NOT NULL,
    order_status text NOT NULL
);
CREATE TABLE hw01.order_items (
    order_item_id bigint NOT NULL,
    order_id bigint NOT NULL,
    product_id bigint NOT NULL,
    quantity integer NOT NULL CHECK (quantity > 0),
    item_list_price_at_sale numeric(12,2) NOT NULL
        CHECK (item_list_price_at_sale >= 0),
    item_standard_cost_at_sale numeric(12,2) NOT NULL
        CHECK (item_standard_cost_at_sale >= 0)
);
COMMIT;
