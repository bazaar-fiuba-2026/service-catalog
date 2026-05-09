DELETE FROM product_images
WHERE id = %s AND product_id = %s AND is_primary = FALSE
RETURNING id
