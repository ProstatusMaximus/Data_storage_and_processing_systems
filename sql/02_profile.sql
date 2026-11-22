-- После импорта CSV в hw01_raw, до загрузки рабочих таблиц.
SELECT 'customers' AS table_name, count(*) AS rows_before,
       count(DISTINCT customer_id::bigint) AS distinct_keys,
       count(*) - count(DISTINCT customer_id::bigint) AS duplicate_or_null_rows,
       count(*) FILTER (WHERE customer_id IS NULL) AS null_keys
FROM hw01_raw.customers
UNION ALL
SELECT 'products', count(*), count(DISTINCT product_id::bigint),
       count(*) - count(DISTINCT product_id::bigint),
       count(*) FILTER (WHERE product_id IS NULL)
FROM hw01_raw.products
UNION ALL
SELECT 'orders', count(*), count(DISTINCT order_id::bigint),
       count(*) - count(DISTINCT order_id::bigint),
       count(*) FILTER (WHERE order_id IS NULL)
FROM hw01_raw.orders
UNION ALL
SELECT 'order_items', count(*), count(DISTINCT order_item_id::bigint),
       count(*) - count(DISTINCT order_item_id::bigint),
       count(*) FILTER (WHERE order_item_id IS NULL)
FROM hw01_raw.order_items;

-- Конфликтующие дубли: одинаковый ID, разные остальные значения.
-- Нулевой результат позволяет безопасно сохранить первую копию.
SELECT 'customers' AS table_name, customer_id::bigint AS duplicate_key
FROM hw01_raw.customers r GROUP BY customer_id::bigint
HAVING count(DISTINCT (to_jsonb(r) - 'source_row' - 'customer_id')) > 1
UNION ALL
SELECT 'products', product_id::bigint FROM hw01_raw.products r
GROUP BY product_id::bigint
HAVING count(DISTINCT (to_jsonb(r) - 'source_row' - 'product_id')) > 1
UNION ALL
SELECT 'orders', order_id::bigint FROM hw01_raw.orders r
GROUP BY order_id::bigint
HAVING count(DISTINCT (to_jsonb(r) - 'source_row' - 'order_id')) > 1
UNION ALL
SELECT 'order_items', order_item_id::bigint FROM hw01_raw.order_items r
GROUP BY order_item_id::bigint
HAVING count(DISTINCT (to_jsonb(r) - 'source_row' - 'order_item_id')) > 1;
