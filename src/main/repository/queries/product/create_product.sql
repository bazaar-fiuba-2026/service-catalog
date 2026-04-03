INSERT INTO products (seller_id, title, description, price)
VALUES (%s, %s, %s, %s)
RETURNING id, seller_id, title, description, price, created_at, updated_at
