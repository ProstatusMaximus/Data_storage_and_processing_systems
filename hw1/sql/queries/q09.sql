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
