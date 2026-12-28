USE olist_ecommerce;

-- 1. Late vs on-time delivery: review score
SELECT CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'Late' ELSE 'On time' END AS delivery_status,
       COUNT(*) AS total_orders,
       ROUND(AVG(r.avg_score), 2) AS avg_review_score
FROM orders o
JOIN (SELECT order_id, AVG(review_score) AS avg_score
      FROM order_reviews
      GROUP BY order_id) r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;

-- 2. Payment type analysis
SELECT payment_type,
       COUNT(DISTINCT order_id) AS total_orders,
       SUM(payment_value) AS total_payment
FROM order_payments
GROUP BY payment_type
ORDER BY total_payment DESC;

-- 3. Top 10 sellers with rank
SELECT seller_id,
       SUM(price) AS total_sales,
       RANK() OVER (ORDER BY SUM(price) DESC) AS sales_rank
FROM order_items
GROUP BY seller_id
ORDER BY sales_rank
LIMIT 10;