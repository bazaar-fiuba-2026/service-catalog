UPDATE product_stock
SET quantity = quantity - %s, updated_at = CURRENT_TIMESTAMP
WHERE product_id = %s AND quantity >= %s
RETURNING product_id, quantity, updated_at
