-- ================================================
-- OLIST E-COMMERCE: EXPLORATORY DATA ANALYSIS
-- Business Question: Who are our most valuable 
-- customers and what drives their behaviour?
-- ================================================

-- 1. How many orders do we have and what's the date range?
SELECT 
    COUNT(*) AS total_orders,
    MIN(order_purchase_timestamp) AS first_order,
    MAX(order_purchase_timestamp) AS last_order
FROM orders;

-- 2. What is the breakdown of order statuses?
SELECT 
    order_status,
    COUNT(*) AS count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM orders
GROUP BY order_status
ORDER BY count DESC;

-- 3. What is the total revenue?
SELECT 
    ROUND(SUM(payment_value)::numeric, 2) AS total_revenue,
    ROUND(AVG(payment_value)::numeric, 2) AS avg_order_value,
    COUNT(DISTINCT order_id) AS total_orders
FROM order_payments;

-- 4. Which product categories generate the most revenue?
SELECT 
    ct.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    ROUND(SUM(oi.price)::numeric, 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 10;

-- 5. Which Brazilian states have the most customers?
SELECT 
    customer_state,
    COUNT(*) AS total_customers
FROM customers
GROUP BY customer_state
ORDER BY total_customers DESC
LIMIT 10;


-- 6. What does monthly revenue growth look like?
SELECT 
    DATE_TRUNC('month', o.order_purchase_timestamp::timestamp) AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value)::numeric, 2) AS monthly_revenue
FROM orders o
JOIN order_payments op ON o.order_id = op.order_id
WHERE o.order_status = 'delivered'
GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp::timestamp)
ORDER BY month;

-- 7. What is the average delivery time in days?
SELECT 
    ROUND(AVG(
        EXTRACT(EPOCH FROM (order_delivered_customer_date::timestamp 
        - order_purchase_timestamp::timestamp)) / 86400
    )::numeric, 1) AS avg_delivery_days,
    ROUND(MIN(
        EXTRACT(EPOCH FROM (order_delivered_customer_date::timestamp 
        - order_purchase_timestamp::timestamp)) / 86400
    )::numeric, 1) AS min_delivery_days,
    ROUND(MAX(
        EXTRACT(EPOCH FROM (order_delivered_customer_date::timestamp 
        - order_purchase_timestamp::timestamp)) / 86400
    )::numeric, 1) AS max_delivery_days
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL;

-- 8. How many customers made repeat purchases?
SELECT 
    purchase_frequency,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM (
    SELECT 
        customer_unique_id,
        COUNT(o.order_id) AS purchase_frequency
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY customer_unique_id
) freq
GROUP BY purchase_frequency
ORDER BY purchase_frequency;