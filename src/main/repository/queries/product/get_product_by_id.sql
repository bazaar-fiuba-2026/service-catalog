SELECT id, seller_id, title, description, price, created_at, updated_at
FROM products
WHERE id = %s
