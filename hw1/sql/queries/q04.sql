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
