SELECT COALESCE(MAX(display_order), -1)::int AS m
FROM product_images
WHERE product_id = %s
