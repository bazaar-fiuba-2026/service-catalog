DELETE FROM product_images
WHERE id = %s AND product_id = %s AND display_order > 0
RETURNING id
