WITH ordered AS (
    SELECT id,
           ROW_NUMBER() OVER (
               PARTITION BY product_id
               ORDER BY display_order, id
           ) - 1 AS new_ord
    FROM product_images
    WHERE product_id = %s
)
UPDATE product_images pi
SET display_order = o.new_ord
FROM ordered o
WHERE pi.id = o.id
