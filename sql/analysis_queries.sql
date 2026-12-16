-- Run these after python main.py --postgres (project tables only).
SELECT COUNT(*) AS valid_orders, SUM(total_amount) AS revenue,
       AVG(total_amount) AS average_order_value FROM ecomm_sales;
SELECT p.category, SUM(s.total_amount) AS revenue
FROM ecomm_sales s JOIN ecomm_orders o USING (order_id)
JOIN ecomm_products p USING (product_id)
GROUP BY p.category ORDER BY revenue DESC;
SELECT c.city, SUM(s.total_amount) AS revenue
FROM ecomm_sales s JOIN ecomm_orders o USING (order_id)
JOIN ecomm_customers c USING (customer_id)
GROUP BY c.city ORDER BY revenue DESC;
SELECT order_month, SUM(total_amount) AS revenue
FROM ecomm_sales GROUP BY order_month ORDER BY order_month;
