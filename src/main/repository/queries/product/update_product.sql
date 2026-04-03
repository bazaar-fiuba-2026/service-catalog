UPDATE products
SET title = %s, description = %s, price = %s, updated_at = CURRENT_TIMESTAMP
WHERE id = %s
