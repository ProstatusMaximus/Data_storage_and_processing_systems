BEGIN;
-- Идентификаторы приводятся к bigint до сравнения: 01 и 1 совпадут.
-- При конфликтующих копиях транзакция прекращается без потери данных.
DO $$
DECLARE t text; k text; conflicts bigint;
BEGIN
    FOR t, k IN SELECT * FROM (VALUES
        ('customers', 'customer_id'), ('products', 'product_id'),
        ('orders', 'order_id'), ('order_items', 'order_item_id')
    ) AS v(table_name, key_name)
    LOOP
        EXECUTE format(
            'SELECT count(*) FROM (SELECT %1$I::bigint FROM hw01_raw.%2$I r '
            'GROUP BY %1$I::bigint HAVING count(DISTINCT '
            '(to_jsonb(r) - ''source_row'' - %3$L)) > 1) d', k, t, k
        ) INTO conflicts;
        IF conflicts > 0 THEN
            RAISE EXCEPTION 'Conflicting duplicate keys in %: %', t, conflicts;
        END IF;
    END LOOP;
END $$;

INSERT INTO hw01.customers
SELECT DISTINCT ON (customer_id::bigint)
    customer_id::bigint, first_name, last_name, gender, dob::date,
    job_title, job_industry_category, wealth_segment,
    deceased_indicator::boolean, owns_car::boolean,
    address, postcode, state, country, property_valuation::numeric
FROM hw01_raw.customers
ORDER BY customer_id::bigint, source_row;

INSERT INTO hw01.products
SELECT DISTINCT ON (product_id::bigint)
    product_id::bigint, brand, product_line, product_class, product_size,
    list_price::numeric, standard_cost::numeric
FROM hw01_raw.products
ORDER BY product_id::bigint, source_row;

INSERT INTO hw01.orders
SELECT DISTINCT ON (order_id::bigint)
    order_id::bigint, customer_id::bigint, order_date::timestamp,
    online_order::boolean, order_status
FROM hw01_raw.orders
ORDER BY order_id::bigint, source_row;

INSERT INTO hw01.order_items
SELECT DISTINCT ON (order_item_id::bigint)
    order_item_id::bigint, order_id::bigint, product_id::bigint,
    quantity::integer, item_list_price_at_sale::numeric,
    item_standard_cost_at_sale::numeric
FROM hw01_raw.order_items
ORDER BY order_item_id::bigint, source_row;

ALTER TABLE hw01.customers ADD CONSTRAINT customers_pk
    PRIMARY KEY (customer_id);
ALTER TABLE hw01.products ADD CONSTRAINT products_pk
    PRIMARY KEY (product_id);
ALTER TABLE hw01.orders ADD CONSTRAINT orders_pk
    PRIMARY KEY (order_id);
ALTER TABLE hw01.order_items ADD CONSTRAINT order_items_pk
    PRIMARY KEY (order_item_id);
ALTER TABLE hw01.orders ADD CONSTRAINT orders_customer_fk
    FOREIGN KEY (customer_id) REFERENCES hw01.customers(customer_id);
ALTER TABLE hw01.order_items ADD CONSTRAINT items_order_fk
    FOREIGN KEY (order_id) REFERENCES hw01.orders(order_id);
ALTER TABLE hw01.order_items ADD CONSTRAINT items_product_fk
    FOREIGN KEY (product_id) REFERENCES hw01.products(product_id);
-- UNIQUE(order_id, product_id) не вводится: повтор товара в заказе допустим.
CREATE INDEX orders_customer_date_idx
    ON hw01.orders(customer_id, order_date, order_id);
CREATE INDEX items_order_idx ON hw01.order_items(order_id);
CREATE INDEX items_product_idx ON hw01.order_items(product_id);
COMMIT;
ANALYZE hw01.customers;
ANALYZE hw01.products;
ANALYZE hw01.orders;
ANALYZE hw01.order_items;
