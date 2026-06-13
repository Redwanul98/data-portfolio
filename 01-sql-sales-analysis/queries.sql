-- ===================================================================
-- Online Retail Sales Analysis — SQL queries
-- Each query answers one business question. Run against sales.db.
-- ===================================================================

-- Q1. Monthly revenue trend (completed orders only)
-- JOIN, date formatting, GROUP BY, aggregation, ORDER BY
SELECT
    strftime('%Y-%m', o.order_date)          AS month,
    ROUND(SUM(i.quantity * i.unit_price), 2) AS revenue,
    COUNT(DISTINCT o.order_id)               AS orders
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY month
ORDER BY month;

-- Q2. Revenue by product category
SELECT
    p.category,
    ROUND(SUM(i.quantity * i.unit_price), 2) AS revenue,
    SUM(i.quantity)                          AS units_sold
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC;

-- Q3. Top 10 products by revenue
SELECT
    p.name, p.category,
    ROUND(SUM(i.quantity * i.unit_price), 2) AS revenue
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'completed'
GROUP BY p.product_id
ORDER BY revenue DESC
LIMIT 10;

-- Q4. Top 10 customers by lifetime value
SELECT
    c.customer_id, c.country,
    COUNT(DISTINCT o.order_id)               AS orders,
    ROUND(SUM(i.quantity * i.unit_price), 2) AS lifetime_value
FROM customers c
JOIN orders o      ON o.customer_id = c.customer_id
JOIN order_items i ON i.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY c.customer_id
ORDER BY lifetime_value DESC
LIMIT 10;

-- Q5. Revenue by country
SELECT
    c.country,
    ROUND(SUM(i.quantity * i.unit_price), 2) AS revenue,
    COUNT(DISTINCT c.customer_id)            AS customers
FROM customers c
JOIN orders o      ON o.customer_id = c.customer_id
JOIN order_items i ON i.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY c.country
ORDER BY revenue DESC;

-- Q6. Average order value (AOV) by month
SELECT
    strftime('%Y-%m', order_date) AS month,
    ROUND(AVG(order_total), 2)    AS avg_order_value
FROM (
    SELECT o.order_id, o.order_date,
           SUM(i.quantity * i.unit_price) AS order_total
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY o.order_id
)
GROUP BY month
ORDER BY month;

-- Q7. New vs returning customers
SELECT
    CASE WHEN orders > 1 THEN 'returning' ELSE 'one-time' END AS segment,
    COUNT(*)                      AS customers,
    ROUND(SUM(lifetime_value), 2) AS revenue
FROM (
    SELECT c.customer_id,
           COUNT(DISTINCT o.order_id)     AS orders,
           SUM(i.quantity * i.unit_price) AS lifetime_value
    FROM customers c
    JOIN orders o      ON o.customer_id = c.customer_id
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY c.customer_id
)
GROUP BY segment;

-- Q8. Running cumulative revenue by month — window function
SELECT
    month, revenue,
    ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS cumulative_revenue
FROM (
    SELECT strftime('%Y-%m', o.order_date) AS month,
           SUM(i.quantity * i.unit_price)  AS revenue
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.status = 'completed'
    GROUP BY month
)
ORDER BY month;
