-- Upgrade legacy schema (is_primary) to display_order; ensure unique index exists.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'product_images'
          AND column_name = 'is_primary'
    ) THEN
        ALTER TABLE product_images ADD COLUMN IF NOT EXISTS display_order INTEGER;

        UPDATE product_images pi
        SET display_order = sub.rn
        FROM (
            SELECT id,
                   ROW_NUMBER() OVER (
                       PARTITION BY product_id
                       ORDER BY is_primary DESC, id
                   ) - 1 AS rn
            FROM product_images
        ) sub
        WHERE pi.id = sub.id;

        ALTER TABLE product_images ALTER COLUMN display_order SET NOT NULL;

        DROP INDEX IF EXISTS product_images_one_primary_per_product;
        ALTER TABLE product_images DROP COLUMN is_primary;
    END IF;
END $$;

CREATE UNIQUE INDEX IF NOT EXISTS product_images_unique_display_order_per_product
    ON product_images (product_id, display_order);
