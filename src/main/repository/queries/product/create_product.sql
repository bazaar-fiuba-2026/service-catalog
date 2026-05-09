WITH new_product AS (
    INSERT INTO products (seller_id, title, description, price, image_url, category_id)
    VALUES (%s, %s, %s, %s, NULL, %s)
    RETURNING id, seller_id, title, description, price, image_url, category_id,
              enabled, admin_enabled, created_at, updated_at
)
SELECT np.id, np.seller_id, np.title, np.description, np.price, np.image_url,
       np.category_id, c.name AS category_name,
       np.created_at, np.updated_at,
       NULL::integer AS quantity,
       np.enabled, np.admin_enabled
FROM new_product np
LEFT JOIN categories c ON np.category_id = c.id
