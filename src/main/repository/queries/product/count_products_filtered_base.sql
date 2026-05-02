SELECT COUNT(*)
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN product_stock ps ON p.id = ps.product_id
