-- E-Commerce Platform Analytics Queries

-- 1. Monthly Revenue by Product Category
-- Helps identify seasonal trends and category performance
-- Excludes cancelled and returned orders to get net revenue
SELECT 
    c.name AS category_name,
    strftime('%Y-%m', o.order_date) AS order_month,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS net_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN categories c ON p.category_id = c.category_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status NOT IN ('cancelled', 'returned')
GROUP BY c.name, order_month
ORDER BY c.name, order_month;

-- 2. Repeat Customer Rate
-- Measures the proportion of customers who have made more than one purchase
WITH customer_orders AS (
    SELECT 
        customer_id,
        COUNT(order_id) AS order_count
    FROM orders
    WHERE status NOT IN ('cancelled')
    GROUP BY customer_id
)
SELECT
    COUNT(CASE WHEN order_count > 1 THEN 1 END) AS repeat_customers_count,
    COUNT(customer_id) AS total_customers_with_orders,
    ROUND(
        CAST(COUNT(CASE WHEN order_count > 1 THEN 1 END) AS REAL) / COUNT(customer_id) * 100, 
        2
    ) AS repeat_customer_rate_pct
FROM customer_orders;

-- 3. Top 10 Products by Revenue
-- Shows which specific items are driving the most revenue
SELECT 
    p.name AS product_name,
    c.name AS category_name,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
    COUNT(DISTINCT oi.order_id) AS unique_orders
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN categories c ON p.category_id = c.category_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status NOT IN ('cancelled', 'returned')
GROUP BY p.name, c.name
ORDER BY total_revenue DESC
LIMIT 10;

-- 4. Average Order Value (AOV) Trends
-- Monitors spending behavior per transaction over time
SELECT 
    strftime('%Y-%m', order_date) AS order_month,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    COUNT(order_id) AS total_orders,
    ROUND(AVG(total_amount), 2) AS average_order_value
FROM orders
WHERE status NOT IN ('cancelled', 'returned')
GROUP BY order_month
ORDER BY order_month;

-- 5. RFM Metrics (Recency, Frequency, Monetary)
-- Base segment data calculation for marketing/segmentation
-- Recency is calculated relative to the latest transaction in the DB
WITH reference_date AS (
    SELECT MAX(order_date) AS max_date FROM orders
),
customer_rfm AS (
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        JULIANDAY((SELECT max_date FROM reference_date)) - JULIANDAY(MAX(o.order_date)) AS recency,
        COUNT(o.order_id) AS frequency,
        SUM(o.total_amount) AS monetary
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status NOT IN ('cancelled', 'returned')
    GROUP BY c.customer_id
)
SELECT 
    customer_id,
    customer_name,
    COALESCE(ROUND(recency, 1), 999.0) AS recency_days,
    frequency,
    COALESCE(ROUND(monetary, 2), 0.0) AS monetary_value
FROM customer_rfm
ORDER BY monetary_value DESC
LIMIT 15;
