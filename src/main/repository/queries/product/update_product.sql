UPDATE products
SET title = %s,
    description = %s,
    price = %s,
    category_id = COALESCE(%s, category_id),
    updated_at = CURRENT_TIMESTAMP
WHERE id = %s
