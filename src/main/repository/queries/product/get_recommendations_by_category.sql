WITH seed_categories AS (
    SELECT DISTINCT p.category_id
    FROM products p
    WHERE p.id = ANY(%s)
      AND p.category_id IS NOT NULL
)
SELECT p.id, p.seller_id, p.title, p.description, p.price,
       p.category_id, c.name AS category_name,
       p.created_at, p.updated_at,
       ps.quantity, p.enabled, p.admin_enabled,
       (
         SELECT COALESCE(
           json_agg(
             json_build_object('id', pi.id, 'url', pi.url, 'display_order', pi.display_order)
             ORDER BY pi.display_order
           ),
           '[]'::json
         )
         FROM product_images pi
         WHERE pi.product_id = p.id
       ) AS images
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN product_stock ps ON p.id = ps.product_id
WHERE p.category_id IN (SELECT category_id FROM seed_categories)
  AND (p.enabled = TRUE AND p.admin_enabled = TRUE)
ORDER BY p.created_at DESC
LIMIT %s
