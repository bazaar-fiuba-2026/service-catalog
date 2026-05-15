INSERT INTO product_images (product_id, url, display_order)
VALUES (%s, %s, %s)
RETURNING id, url, display_order
