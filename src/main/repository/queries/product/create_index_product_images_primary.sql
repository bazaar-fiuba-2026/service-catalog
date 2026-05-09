CREATE UNIQUE INDEX IF NOT EXISTS product_images_one_primary_per_product
    ON product_images (product_id)
    WHERE is_primary
