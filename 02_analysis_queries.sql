USE olist_ecommerce;

-- 1. Order status-wise count
SELECT order_status, COUNT(*) AS total_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- 2. Monthly orders
SELECT DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
       COUNT(*) AS total_orders
FROM orders
GROUP BY month
ORDER BY month;

-- 3. Total sales and freight
SELECT SUM(price) AS total_sales,
       SUM(freight_value) AS total_freight
FROM order_items;

-- 4. Top 10 product categories by sales
SELECT COALESCE(t.product_category_name_english,
                p.product_category_name) AS category,
       SUM(oi.price) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN category_translation t
       ON p.product_category_name = t.product_category_name
GROUP BY category
ORDER BY total_sales DESC
LIMIT 10;