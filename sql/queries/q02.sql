-- Q02. Сумма стоимости позиций по брендам.
SELECT p.brand,
       sum(i.item_list_price_at_sale * i.quantity) AS total_order_value
FROM hw01.order_items i
JOIN hw01.products p USING (product_id)
GROUP BY p.brand
ORDER BY total_order_value DESC, p.brand;
