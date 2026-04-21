UPDATE products
SET title = %s,
    description = %s,
    price = %s,
    image_url = COALESCE(%s, image_url),
    category_id = COALESCE(%s, category_id),
    updated_at = CURRENT_TIMESTAMP
WHERE id = %s
