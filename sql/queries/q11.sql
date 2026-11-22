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
