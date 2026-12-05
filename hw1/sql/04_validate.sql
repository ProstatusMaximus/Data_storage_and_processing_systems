-- Наличие настоящих ограничений в каталоге PostgreSQL.
SELECT conrelid::regclass AS table_name, conname, contype,
       pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE connamespace = 'hw01'::regnamespace AND contype IN ('p', 'f')
ORDER BY conrelid::regclass::text, contype, conname;

SELECT 'customers' AS table_name, count(*) AS rows_after,
       count(DISTINCT customer_id) AS distinct_keys FROM hw01.customers
UNION ALL
SELECT 'products', count(*), count(DISTINCT product_id) FROM hw01.products
UNION ALL
SELECT 'orders', count(*), count(DISTINCT order_id) FROM hw01.orders
UNION ALL
SELECT 'order_items', count(*), count(DISTINCT order_item_id)
FROM hw01.order_items;

SELECT 'orders.customer_id' AS relation, count(*) AS orphan_count
FROM hw01.orders o LEFT JOIN hw01.customers c USING (customer_id)
WHERE c.customer_id IS NULL
UNION ALL
SELECT 'order_items.order_id', count(*)
FROM hw01.order_items i LEFT JOIN hw01.orders o USING (order_id)
WHERE o.order_id IS NULL
UNION ALL
SELECT 'order_items.product_id', count(*)
FROM hw01.order_items i LEFT JOIN hw01.products p USING (product_id)
WHERE p.product_id IS NULL;

-- Проверка возможных, но не заданных предметной областью зависимостей.
SELECT postcode, count(DISTINCT state) AS state_count
FROM hw01.customers GROUP BY postcode
HAVING count(DISTINCT state) > 1 ORDER BY postcode;

SELECT min(order_date) AS first_order, max(order_date) AS last_order,
       count(*) AS orders_count FROM hw01.orders;
