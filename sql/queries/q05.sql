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
