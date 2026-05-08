SELECT p.id, p.seller_id, p.title, p.description, p.price, p.image_url,
       p.category_id, c.name AS category_name,
       p.created_at, p.updated_at,
       ps.quantity, p.enabled, p.admin_enabled
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN product_stock ps ON p.id = ps.product_id
ORDER BY p.created_at DESC
