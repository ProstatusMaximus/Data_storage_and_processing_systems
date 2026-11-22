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
