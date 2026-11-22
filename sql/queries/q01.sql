-- Q01. Пять продуктов с максимальной средней ценой продажи.
-- AVG по позициям, без взвешивания на quantity, как в условии.
SELECT product_id,
       round(avg(item_list_price_at_sale), 2) AS avg_sale_price
FROM hw01.order_items
GROUP BY product_id
ORDER BY avg(item_list_price_at_sale) DESC, product_id
LIMIT 5;
