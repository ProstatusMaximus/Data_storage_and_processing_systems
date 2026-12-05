-- PostgreSQL. Цены и себестоимость хранятся в исходных денежных единицах.
-- Статусы не фильтруются, кроме специально оговоренного запроса 9.

-- Q01. Пять продуктов с максимальной средней ценой продажи.
-- AVG по позициям, без взвешивания на quantity, как в условии.
SELECT product_id,
       round(avg(item_list_price_at_sale), 2) AS avg_sale_price
FROM hw01.order_items
GROUP BY product_id
ORDER BY avg(item_list_price_at_sale) DESC, product_id
LIMIT 5;

-- Q02. Сумма стоимости позиций по брендам.
SELECT p.brand,
       sum(i.item_list_price_at_sale * i.quantity) AS total_order_value
FROM hw01.order_items i
JOIN hw01.products p USING (product_id)
GROUP BY p.brand
ORDER BY total_order_value DESC, p.brand;

-- Q03. Количество заказов по году и месяцу.
SELECT extract(year FROM order_date)::integer AS year,
       extract(month FROM order_date)::integer AS month,
       count(*) AS order_count
FROM hw01.orders
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q04. Максимальная стандартная себестоимость внутри линейки.
-- При равенстве максимума выводятся все продукты с этой стоимостью.
WITH ranked AS (
    SELECT product_id, product_line, standard_cost,
           dense_rank() OVER (
               PARTITION BY product_line ORDER BY standard_cost DESC
           ) AS cost_rank
    FROM hw01.products
)
SELECT product_id, product_line, standard_cost
FROM ranked WHERE cost_rank = 1
ORDER BY product_line, product_id;

-- Q05. Количество и стоимость заказов по статусам.
-- Предварительная агрегация исключает повторный подсчет заказов.
WITH order_totals AS (
    SELECT order_id,
           sum(item_list_price_at_sale * quantity) AS order_value
    FROM hw01.order_items GROUP BY order_id
)
SELECT o.order_status, count(*) AS order_count,
       sum(coalesce(t.order_value, 0)) AS total_order_value
FROM hw01.orders o
LEFT JOIN order_totals t USING (order_id)
GROUP BY o.order_status
ORDER BY o.order_status;

-- Q06. Клиенты без заказов.
SELECT c.customer_id, c.last_name, c.first_name
FROM hw01.customers c
WHERE NOT EXISTS (
    SELECT 1 FROM hw01.orders o WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;

-- Q07. Максимальная и минимальная оценка имущества в каждом штате.
-- Выводятся все клиенты, разделяющие минимум или максимум.
WITH ranked AS (
    SELECT state, property_valuation, last_name, first_name, customer_id,
           min(property_valuation) OVER (PARTITION BY state) AS min_value,
           max(property_valuation) OVER (PARTITION BY state) AS max_value
    FROM hw01.customers WHERE property_valuation IS NOT NULL
)
SELECT state, property_valuation, last_name, first_name
FROM ranked
WHERE property_valuation IN (min_value, max_value)
ORDER BY state, property_valuation, customer_id;

-- Q08. Клиенты, покупавшие товары ровно одной продуктовой линейки.
-- Пустые заказы без позиций в число покупок не входят.
SELECT o.customer_id, min(p.product_line) AS product_line,
       count(DISTINCT o.order_id) AS order_count
FROM hw01.orders o
JOIN hw01.order_items i USING (order_id)
JOIN hw01.products p USING (product_id)
GROUP BY o.customer_id
HAVING count(DISTINCT p.product_line) = 1
ORDER BY o.customer_id;

-- Q09. Категорией принят product_class (в исходной схеме нет category).
-- Знаменатель: уникальные заказы, содержащие эту категорию.
-- Заказ из нескольких категорий учитывается в каждой из них один раз.
SELECT p.product_class,
       count(DISTINCT o.order_id) AS all_orders,
       count(DISTINCT o.order_id) FILTER (
           WHERE o.order_status = 'Cancelled'
       ) AS cancelled_orders,
       round(100.0 * count(DISTINCT o.order_id) FILTER (
           WHERE o.order_status = 'Cancelled'
       ) / nullif(count(DISTINCT o.order_id), 0), 2) AS cancelled_pct
FROM hw01.products p
LEFT JOIN hw01.order_items i USING (product_id)
LEFT JOIN hw01.orders o USING (order_id)
GROUP BY p.product_class
ORDER BY p.product_class;

-- Q10. Сегментация всех клиентов, включая клиентов без заказов.
WITH counts AS (
    SELECT c.customer_id, count(o.order_id) AS order_count
    FROM hw01.customers c
    LEFT JOIN hw01.orders o USING (customer_id)
    GROUP BY c.customer_id
), segmented AS (
    SELECT CASE WHEN order_count > 10 THEN 'High'
                WHEN order_count BETWEEN 5 AND 10 THEN 'Medium'
                ELSE 'Low' END AS segment
    FROM counts
), segments(segment, sort_order) AS (
    VALUES ('High', 1), ('Medium', 2), ('Low', 3)
)
SELECT s.segment, count(c.segment) AS customer_count
FROM segments s LEFT JOIN segmented c USING (segment)
GROUP BY s.segment, s.sort_order
ORDER BY s.sort_order;

-- Q11. Максимальное время между соседними заказами, в сутках.
-- Дробные сутки сохраняются; порядок при совпадении времени задает order_id.
WITH sequenced AS (
    SELECT customer_id, order_date,
           lag(order_date) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
           ) AS previous_order_date
    FROM hw01.orders
), gaps AS (
    SELECT customer_id,
           max(extract(epoch FROM (order_date - previous_order_date))
               / 86400.0) AS max_gap_days
    FROM sequenced
    WHERE previous_order_date IS NOT NULL
    GROUP BY customer_id
)
SELECT c.customer_id, c.first_name, c.last_name, c.job_title,
       round(g.max_gap_days, 6) AS max_gap_days
FROM gaps g JOIN hw01.customers c USING (customer_id)
ORDER BY c.customer_id;
