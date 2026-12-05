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
