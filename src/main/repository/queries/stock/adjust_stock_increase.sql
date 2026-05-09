UPDATE product_stock
SET quantity = quantity + %s, updated_at = CURRENT_TIMESTAMP
WHERE product_id = %s
RETURNING product_id, quantity, updated_at
