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
