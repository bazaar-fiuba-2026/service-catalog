INSERT INTO product_images (product_id, url, is_primary)
SELECT p.id, p.image_url, TRUE
FROM products p
WHERE p.image_url IS NOT NULL
  AND length(trim(p.image_url)) > 0
  AND NOT EXISTS (
      SELECT 1 FROM product_images pi
      WHERE pi.product_id = p.id AND pi.is_primary = TRUE
  )
