-- Q06. Клиенты без заказов.
SELECT c.customer_id, c.last_name, c.first_name
FROM hw01.customers c
WHERE NOT EXISTS (
    SELECT 1 FROM hw01.orders o WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;
