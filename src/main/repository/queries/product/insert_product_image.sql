INSERT INTO product_images (product_id, url, is_primary)
VALUES (%s, %s, %s)
RETURNING id, url, is_primary
