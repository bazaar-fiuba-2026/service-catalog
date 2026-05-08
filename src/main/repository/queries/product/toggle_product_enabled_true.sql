UPDATE products SET enabled = TRUE, updated_at = CURRENT_TIMESTAMP WHERE id = %s AND admin_enabled = TRUE
