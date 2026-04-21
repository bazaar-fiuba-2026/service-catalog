INSERT INTO categories (name) VALUES (%s)
RETURNING id, name
