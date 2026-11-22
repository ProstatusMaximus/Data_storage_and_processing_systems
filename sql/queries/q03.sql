-- Q03. Количество заказов по году и месяцу.
SELECT extract(year FROM order_date)::integer AS year,
       extract(month FROM order_date)::integer AS month,
       count(*) AS order_count
FROM hw01.orders
GROUP BY 1, 2
ORDER BY 1, 2;
