INSERT INTO product_stock (product_id, quantity)
VALUES (%s, %s)
RETURNING product_id, quantity, updated_at
