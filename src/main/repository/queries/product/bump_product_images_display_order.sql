-- Shift orders out of the 0..MAX range so a follow-up UPDATE can assign final 0..n-1
-- without violating (product_id, display_order) mid-statement.
UPDATE product_images
SET display_order = display_order + %s
WHERE product_id = %s
